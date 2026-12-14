from test_extensions import client, task, variant
from test_workflow import call, prepared


def test_retry_cue_is_distinct_from_initial_plan_and_precedes_help(client):
    plan, _, _ = prepared(client)
    version = plan["version_id"]
    base = variant(client, version, "cue-01-base")
    alternate = variant(client, version, "cue-02-retry")
    public = call(client, "GET", "/patient/plan", "patient").json()["data"]["items"][0]
    assert public["audio_asset_ids"] == [base]
    assert public["explanation_variants"] == [
        {"variant_id": "cue-01-base", "dimension": "quantity", "audio_asset_id": base}
    ]
    assert call(client, "GET", f"/assets/{alternate}", "patient").status_code == 200
    t = task(client, version)
    first = call(client, "POST", "/teachback/attempts", "patient",
                 {"task_id": t["task_id"], "quantity": 2}).json()["data"]
    assert first["action"] == "explain" and first["variant_id"] == "cue-02-retry"
    t = task(client, version)
    second = call(client, "POST", "/teachback/attempts", "patient",
                  {"task_id": t["task_id"], "quantity": 2}).json()["data"]
    assert second["action"] == "explain" and second["variant_id"] == "cue-01-base"
    t = task(client, version)
    third = call(client, "POST", "/teachback/attempts", "patient",
                 {"task_id": t["task_id"], "quantity": 2}).json()["data"]
    assert third["action"] == "help" and third["variant_id"] is None
