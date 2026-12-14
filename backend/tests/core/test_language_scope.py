from test_extensions import client, variant, upload, audio_bytes
from test_workflow import call, prepared


def test_reviewed_languages_never_substitute_and_cannot_reset_budget(client):
    plan, _, _ = prepared(client)
    v = plan["version_id"]
    ta = variant(client, v, "tamil-cue")
    en = upload(client, audio_bytes(), "audio/wav").json()["data"]["asset_id"]
    response=call(client,"POST","/variants",body={"version_id":v,"item_id":"item-circle",
        "variant_id":"english-cue","dimension":"quantity","language":"en","script":"Fixture, not a reviewed recording.",
        "audio_asset_id":en,"confirmed":True})
    assert response.status_code==200
    for lang,expected in [("ta",[ta]),("en",[en]),("hi",[]),("te",[]),("ml",[])]:
        p=call(client,"GET",f"/patient/plan?language={lang}","patient").json()["data"]["items"][0]
        assert p["audio_asset_ids"]==expected
    assert call(client,"GET","/patient/plan?language=xx","patient").status_code==422
    req={"version_id":v,"item_id":"item-circle","dimension":"quantity"}
    tasks=[call(client,"POST","/teachback/tasks","patient",{**req,"language":lang}).json()["data"]
           for lang in ("ta","en")]
    assert tasks[0]["task_id"]!=tasks[1]["task_id"]
    for issued,expected in zip(tasks,["tamil-cue","english-cue"]):
        r=call(client,"POST","/teachback/attempts","patient",{"task_id":issued["task_id"],"quantity":2})
        assert r.json()["data"]["variant_id"]==expected
    third=call(client,"POST","/teachback/tasks","patient",{**req,"language":"te"}).json()["data"]
    assert third["attempt_number"]==3
    assert call(client,"POST","/teachback/attempts","patient",
        {"task_id":third["task_id"],"quantity":2}).json()["data"]["action"]=="help"
    assert call(client,"POST","/teachback/tasks","patient",{**req,"language":"ml"}).json()["code"]=="HELP_REQUIRED"
