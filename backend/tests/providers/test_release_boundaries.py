"""Additional C-authored boundary tests, no live providers or real clinical data."""
import asyncio
import copy
import io
import json
import threading
import wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from app.main import create_app
from app.core.ports import SelectionDecision

BASE=json.loads(Path("contracts/fixtures/complete-draft.json").read_text())
SESSIONS={r:{"role":r,"patient_id":"demo-patient","actor":"fixture-"+r}
          for r in ("patient","reviewer","caregiver")}
SESSIONS["other"]={"role":"patient","patient_id":"other-patient","actor":"fixture-other"}


def api(c, method, path, body=None, role="reviewer"):
    return c.request(method,"/api/v1"+path,json=body,headers={"Authorization":"Bearer "+role})


def approve(c, previous=None):
    draft=api(c,"POST","/drafts",copy.deepcopy(BASE)).json()["data"]
    result=api(c,"POST",f"/drafts/{draft['id']}/approve",{"expected_revision":draft["revision"],
        "expected_current_version":previous,"confirmed":True})
    assert result.status_code==200,result.text
    return result.json()["data"]["version_id"]


def audio(c):
    output=io.BytesIO()
    with wave.open(output,"wb") as wav:
        wav.setnchannels(1); wav.setsampwidth(2); wav.setframerate(8000); wav.writeframes(b"\0\0"*80)
    result=c.post("/api/v1/assets",content=output.getvalue(),
        headers={"Authorization":"Bearer reviewer","Content-Type":"audio/wav"})
    assert result.status_code==200,result.text
    return result.json()["data"]["asset_id"]


def variant(c, version, asset, **changes):
    return api(c,"POST","/variants",dict({"version_id":version,"item_id":"item-circle",
        "dimension":"quantity","variant_id":"approved-quantity","language":"ta",
        "script":"Fictional test placeholder; not reviewed Tamil","audio_asset_id":asset,
        "confirmed":True},**changes))


def fail_attempt(c, version):
    task=api(c,"POST","/teachback/tasks",{"version_id":version,"item_id":"item-circle",
        "dimension":"quantity"},"patient").json()["data"]
    return api(c,"POST","/teachback/attempts",{"task_id":task["task_id"],"quantity":2},"patient")


@pytest.fixture
def scenario(tmp_path):
    with TestClient(create_app(tmp_path/"boundary.db",SESSIONS)) as c:
        version=approve(c)
        yield c,version


def test_unsupported_language_cannot_enter_approved_registry(scenario):
    c,version=scenario
    result=variant(c,version,audio(c),language="xx")
    assert result.status_code==422 and result.json()["code"]=="INVALID_REQUEST"
    plan=api(c,"GET","/patient/plan",role="patient").json()["data"]
    assert plan["items"][0]["explanation_variants"]==[]


def test_pending_audio_and_missing_audio_cannot_be_published(scenario):
    c,version=scenario; asset=audio(c)
    assert variant(c,version,asset,confirmed=False).json()["code"]=="REVIEW_REQUIRED"
    assert api(c,"GET",f"/assets/{asset}",role="patient").status_code==403
    assert variant(c,version,"does-not-exist").status_code==404
    result=fail_attempt(c,version).json()["data"]
    assert result["action"]=="help" and result["variant_id"] is None


def test_audio_is_scoped_and_script_hidden_after_approval(scenario):
    c,version=scenario; asset=audio(c)
    assert variant(c,version,asset).status_code==200
    assert c.get("/api/v1/assets/"+asset).status_code==401
    assert api(c,"GET",f"/assets/{asset}",role="other").status_code==404
    assert api(c,"GET",f"/assets/{asset}",role="caregiver").status_code==403
    response=api(c,"GET",f"/assets/{asset}",role="patient")
    assert response.status_code==200 and response.headers["cache-control"]=="no-store"
    public=api(c,"GET","/variants/approved-quantity",role="patient").json()["data"]
    assert "script" not in public
    assert variant(c,version,asset,script="replacement attempt").json()["code"]=="VARIANT_EXISTS"


@pytest.mark.parametrize("output", [{"variant_id":"approved-quantity","mode":"tuned","language":"en"},
    {"variant_id":"approved-quantity","mode":"fabricated"}, None])
def test_malformed_selector_output_falls_back_to_reviewed_variant(scenario,output):
    c,version=scenario
    assert variant(c,version,audio(c)).status_code==200
    class Malformed:
        async def select(self,context): return output
    c.app.state.selector=Malformed()
    result=fail_attempt(c,version).json()["data"]
    assert result["variant_id"]=="approved-quantity"
    assert result["policy_mode"]=="rules" and result["provider_fallback"] is True
    assert result["action"]=="explain" and result["correct"] is False


def test_actual_selector_timeout_cancels_and_uses_rules(scenario):
    c,version=scenario
    assert variant(c,version,audio(c)).status_code==200
    cancelled=threading.Event()
    class Slow:
        async def select(self,context):
            try: await asyncio.sleep(60)
            finally: cancelled.set()
    c.app.state.selector=Slow()
    result=fail_attempt(c,version).json()["data"]
    assert cancelled.is_set()
    assert result["variant_id"]=="approved-quantity" and result["provider_fallback"] is True


def test_version_change_while_selector_waits_rejects_old_attempt(scenario):
    c,version=scenario
    assert variant(c,version,audio(c)).status_code==200
    entered=threading.Event(); release=threading.Event()
    class Paused:
        async def select(self,context):
            entered.set()
            while not release.is_set(): await asyncio.sleep(.005)
            return SelectionDecision(variant_id="approved-quantity",mode="base")
    c.app.state.selector=Paused()
    with ThreadPoolExecutor(max_workers=1) as pool:
        pending=pool.submit(fail_attempt,c,version)
        try:
            assert entered.wait(1),"selector was not reached"
            next_version=approve(c,version)
        finally:
            release.set()
        result=pending.result(timeout=3)
    assert result.status_code==409 and result.json()["code"]=="VERSION_CONFLICT"
    assert api(c,"GET","/patient/plan",role="patient").json()["data"]["version_id"]==next_version
    with c.app.state.database.transaction() as db:
        assert db.execute("SELECT count(*) FROM attempts").fetchone()[0]==0


@pytest.mark.parametrize("damage", ["missing", "wrong_mime", "wrong_patient"])
def test_missing_stored_asset_is_not_offered_for_replay(scenario,damage):
    # Fault injection models a corrupted/incomplete restore, not a supported delete API.
    c,version=scenario; asset=audio(c)
    assert variant(c,version,asset).status_code==200
    with c.app.state.database.transaction() as db:
        if damage == "missing": db.execute("DELETE FROM assets WHERE id=?",(asset,))
        elif damage == "wrong_mime": db.execute("UPDATE assets SET mime='image/png' WHERE id=?",(asset,))
        else: db.execute("UPDATE assets SET patient='other-patient' WHERE id=?",(asset,))
    result=fail_attempt(c,version).json()["data"]
    assert result["action"]=="help" and result["variant_id"] is None

    item=api(c,"GET","/patient/plan",role="patient").json()["data"]["items"][0]
    assert item["audio_status"]=="unavailable" and item["explanation_variants"]==[]
    assert api(c,"GET","/variants/approved-quantity",role="patient").status_code != 200
