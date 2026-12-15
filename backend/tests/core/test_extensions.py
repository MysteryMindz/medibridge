import io
import json
import wave
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import pytest
from PIL import Image
from fastapi.testclient import TestClient
from app.main import create_app
from app.core.ports import ExtractionResult, SelectionDecision
from test_workflow import BASE, SESSIONS, call, draft, approve, prepared


@pytest.fixture
def client(tmp_path):
    with TestClient(create_app(tmp_path/"test.db",SESSIONS)) as c:
        yield c


def image_bytes():
    out=io.BytesIO()
    Image.new("RGB",(32,32),"white").save(out,format="PNG")
    return out.getvalue()


def audio_bytes():
    out=io.BytesIO()
    with wave.open(out,"wb") as audio:
        audio.setnchannels(1); audio.setsampwidth(2); audio.setframerate(8000)
        audio.writeframes(b"\x00\x00"*800)
    return out.getvalue()


def upload(c,raw,kind):
    return c.post("/api/v1/assets",content=raw,headers={"Authorization":"Bearer reviewer","Content-Type":kind})


def task(c,version,dimension="quantity"):
    return call(c,"POST","/teachback/tasks","patient",{"version_id":version,"item_id":"item-circle","dimension":dimension}).json()["data"]


def variant(c,version,name="quantity-first"):
    asset=upload(c,audio_bytes(),"audio/wav").json()["data"]["asset_id"]
    response=call(c,"POST","/variants",body={"version_id":version,"item_id":"item-circle","dimension":"quantity","variant_id":name,"script":"Fictional test audio only","audio_asset_id":asset,"confirmed":True})
    assert response.status_code==200,response.text
    return asset


def test_source_validation_and_scope(client):
    assert upload(client,b"<script/>","image/png").status_code==422
    assert upload(client,b"bad","text/html").status_code==415
    response=upload(client,image_bytes(),"image/png")
    assert response.status_code==200
    asset=response.json()["data"]["asset_id"]
    assert call(client,"GET",f"/assets/{asset}","patient").status_code!=200
    assert call(client,"GET",f"/assets/{asset}","other").status_code==404
    draft_response=call(client,"POST","/drafts/from-source",body={"source_id":asset})
    d=draft_response.json()["data"]
    assert approve(client,d).status_code==409
    assert call(client,"POST",f"/drafts/{d['id']}/extract",body={"expected_revision":1}).status_code==503


def test_extractor_only_updates_draft(client):
    class Fake:
        async def extract(self,image,mime_type):
            return ExtractionResult(items=BASE["items"])
    client.app.state.extractor=Fake()
    asset=upload(client,image_bytes(),"image/png").json()["data"]["asset_id"]
    d=call(client,"POST","/drafts/from-source",body={"source_id":asset}).json()["data"]
    extracted=call(client,"POST",f"/drafts/{d['id']}/extract",body={"expected_revision":1})
    assert extracted.status_code==200,extracted.text
    assert extracted.json()["data"]["approved"] is False
    assert call(client,"GET","/patient/plan","patient").status_code==409
    assert approve(client,extracted.json()["data"]).status_code==200


def test_plan_diff_and_old_version_rejection(client):
    first,_,_=prepared(client)
    changed=json.loads(json.dumps(BASE)); changed["items"][0]["quantity"]=2
    second=approve(client,draft(client,changed),first["version_id"]).json()["data"]
    changes=call(client,"GET",f"/plans/{second['version_id']}/changes","patient").json()["data"]
    assert changes["changes"]==[{"item_id":"item-circle","dimensions":["quantity"],"kind":"changed"}]
    assert "before" not in str(changes)
    assert call(client,"GET",f"/plans/{first['version_id']}/changes","patient").status_code==409
    assert call(client,"POST",f"/plans/{second['version_id']}/revoke",body={"reason":"demo end"}).status_code==200
    assert call(client,"GET","/patient/plan","patient").status_code==409


def test_attempt_correctness_idempotency_and_help(client):
    p,_,_=prepared(client)
    t=task(client,p["version_id"])
    assert "expected" not in t and "quantity" not in t
    wrong={"task_id":t["task_id"],"quantity":2}
    response=call(client,"POST","/teachback/attempts","patient",wrong)
    assert response.status_code==200,response.text
    assert response.json()["data"]["action"]=="help"
    assert call(client,"POST","/teachback/attempts","patient",wrong).json()["data"]==response.json()["data"]
    assert call(client,"POST","/teachback/attempts","patient",{"task_id":t["task_id"],"quantity":1}).status_code==409
    help_data=call(client,"GET","/reviewer/help","caregiver").json()["data"]["requests"]
    assert len(help_data)==1 and help_data[0]["resolved"] is None
    next_task=task(client,p["version_id"])
    assert next_task["task_id"]!=t["task_id"]
    correct=call(client,"POST","/teachback/attempts","patient",{"task_id":next_task["task_id"],"quantity":1})
    assert correct.json()["data"]["correct"] is True
    summary=call(client,"GET","/caregiver/summary","caregiver").json()["data"]
    assert summary["unresolved_dimensions"]==[]
    assert summary["reports"]==[]


def test_selector_whitelist_fallback_and_retry_limit(client):
    class Invalid:
        async def select(self,context): return SelectionDecision(variant_id="foreign-id",mode="tuned")
    client.app.state.selector=Invalid()
    p,_,_=prepared(client)
    asset=variant(client,p["version_id"])
    assert call(client,"GET",f"/assets/{asset}","patient").status_code==200
    manifest=call(client,"GET","/patient/plan","patient").json()["data"]["items"][0]
    assert manifest["audio_status"]=="partial"
    assert manifest["explanation_variants"][0]["variant_id"]=="quantity-first"
    t=task(client,p["version_id"])
    out=call(client,"POST","/teachback/attempts","patient",{"task_id":t["task_id"],"quantity":2}).json()["data"]
    assert out["variant_id"]=="quantity-first" and out["provider_fallback"] is True and out["policy_mode"]=="rules"
    for _ in range(2):
        t=task(client,p["version_id"])
        call(client,"POST","/teachback/attempts","patient",{"task_id":t["task_id"],"quantity":2})
    response=call(client,"POST","/teachback/tasks","patient",{"version_id":p["version_id"],"item_id":"item-circle","dimension":"quantity"})
    assert response.json()["code"]=="HELP_REQUIRED"
    replacement=approve(client,draft(client),p["version_id"]).json()["data"]
    assert call(client,"GET",f"/assets/{asset}","patient").status_code==403
    assert task(client,replacement["version_id"])["attempt_number"]==1


def test_timeline_scope_and_rejection_evidence(client):
    p,_,body=prepared(client)
    call(client,"POST","/reports","patient",{**body,"validation_id":"invalid"},"rejected")
    timeline=call(client,"GET","/reviewer/timeline").json()["data"]["events"]
    assert any(e["kind"]=="BLOCKED_VALIDATION_EXPIRED" for e in timeline)
    assert all(e["actor"] for e in timeline)
    assert call(client,"GET","/reviewer/timeline","patient").status_code==403


def test_version_switch_race_is_serialized(client):
    first,_,report=prepared(client)
    replacement=draft(client)
    with ThreadPoolExecutor(max_workers=2) as pool:
        a=pool.submit(approve,client,replacement,first["version_id"])
        b=pool.submit(call,client,"POST","/reports","patient",report,"race")
        approved,reported=a.result(),b.result()
    assert approved.status_code==200
    assert reported.status_code in (200,409)
    assert call(client,"POST","/reports","patient",report,"after-race").json()["code"]=="VERSION_CONFLICT"


def test_wrong_item_and_nonexistent_source(client):
    data=json.loads(json.dumps(BASE))
    second={**data["items"][0],"item_id":"item-square","symbol":"square"}
    data["items"].append(second)
    p=approve(client,draft(client,data)).json()["data"]
    binding=call(client,"POST","/packages/enroll",body={"version_id":p["version_id"],"item_id":"item-circle"}).json()["data"]
    assert "<svg" in binding["qr_svg"]
    response=call(client,"POST","/packages/validate","patient",{"version_id":p["version_id"],"item_id":"item-square","occurrence_id":"2026-12-15T08:00","token":binding["token"]})
    assert response.json()["code"]=="WRONG_PACKAGE"
    data["source_reference"]="asset:does-not-exist"
    assert call(client,"POST","/drafts",body=data).status_code==404



def test_time_task_requires_all_approved_slots(client):
    data=json.loads(json.dumps(BASE))
    data['items'][0]['times']=['08:00','20:00']
    p=approve(client,draft(client,data)).json()['data']
    t=task(client,p['version_id'],'time')
    choices=[o['choice_id'] for o in t['options'] if o['time'] in ('08:00','20:00')]
    partial=call(client,'POST','/teachback/attempts','patient',{'task_id':t['task_id'],'choice_ids':choices[:1]})
    assert partial.json()['data']['correct'] is False
    next_task=task(client,p['version_id'],'time')
    complete=[o['choice_id'] for o in next_task['options'] if o['time'] in ('08:00','20:00')]
    assert call(client,'POST','/teachback/attempts','patient',{'task_id':next_task['task_id'],'choice_ids':complete}).json()['data']['correct'] is True


def test_shared_schema_has_concrete_responses(client):
    schema=client.get('/openapi.json').json()
    assert 'PatientPlanView' in schema['components']['schemas']
    assert 'ReportView' in schema['components']['schemas']
    assert 'AttemptView' in schema['components']['schemas']
    assert schema['paths']['/api/v1/reports']['post']['responses']['200']['content']['application/json']['schema']['$ref'].endswith('Reply_ReportView_')


@pytest.mark.parametrize("scenario", ["help", "language", "audio"])
def test_selector_help_and_clip_revalidation(client, scenario):
    plan, _, _ = prepared(client)
    version = plan["version_id"]
    variant(client, version)
    other = upload(client, audio_bytes(), "audio/wav").json()["data"]["asset_id"]

    class Selector:
        async def select(self, context):
            if scenario == "help":
                return SelectionDecision(variant_id=None, mode="tuned")
            with client.app.state.database.transaction() as db:
                if scenario == "language":
                    db.execute("UPDATE variants SET language='other'")
                else:
                    db.execute("UPDATE variants SET audio=?", (other,))
            return SelectionDecision(variant_id="quantity-first", mode="tuned")

    client.app.state.selector = Selector()
    body = {"task_id": task(client, version)["task_id"], "quantity": 2}
    result = call(client, "POST", "/teachback/attempts", "patient", body).json()["data"]
    assert result["action"] == "help" and result["variant_id"] is None
    assert result["provider_fallback"] == (scenario != "help")
    assert result["policy_mode"] == ("tuned" if scenario == "help" else "rules")
    assert call(client, "POST", "/teachback/attempts", "patient", body).json()["data"] == result


def test_reviewed_cache_exact_hit_miss_and_pending(client, tmp_path, monkeypatch):
    import hashlib
    from app.providers.factory import build_selector
    from app.providers.local_selector import PROMPT
    from app.providers.rules import RulesSelector

    plan, _, _ = prepared(client)
    version = plan["version_id"]
    variant(client, version)
    request = dict(topic="quantity", language="ta", error="one_extra", failures=1,
                   candidates=[{"id":"v0","strategy":"count"}], previous_strategy=None, used=[])
    prompt = PROMPT + json.dumps(request, sort_keys=True, separators=(",", ":"))
    path = tmp_path / "review.json"
    data = dict(reviewed=False, adapter_sha256="a"*64,
                clips=[dict(dimension="quantity", language="ta", strategy="count",
                            sha256=hashlib.sha256(audio_bytes()).hexdigest())],
                answers={hashlib.sha256(prompt.encode()).hexdigest():"HELP"})
    monkeypatch.setenv("MEDIBRIDGE_REVIEWED_SELECTOR",str(path))
    path.write_text(json.dumps(data))
    assert isinstance(build_selector(), RulesSelector)
    data["reviewed"] = True
    path.write_text(json.dumps(data))
    client.app.state.selector = build_selector()
    assert client.app.state.selector.status == "reviewed_tuned_cache"
    def wrong():
        body = {"task_id":task(client,version)["task_id"],"quantity":2}
        return call(client,"POST","/teachback/attempts","patient",body).json()["data"]
    first = wrong()
    assert first["policy_mode"] == "tuned" and first["action"] == "help"
    second = wrong()
    assert second["policy_mode"] == "rules" and second["provider_fallback"]
    assert second["variant_id"] == "quantity-first"
