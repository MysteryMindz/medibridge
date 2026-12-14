"""One fictional release story spanning reviewer, patient and caregiver roles."""
import copy

from test_extensions import variant
from test_workflow import BASE, approve, call, client, draft


def test_review_retry_tag_and_reteach(client):
    fixture = copy.deepcopy(BASE)
    fixture["items"][0]["quantity"] = None
    initial = draft(client, fixture)
    assert approve(client, initial).json()["code"] == "REVIEW_REQUIRED"
    assert call(client, "GET", "/patient/plan", "patient").status_code == 409
    repaired = call(client, "PATCH", f"/drafts/{initial['id']}",
                    body={**BASE, "expected_revision": initial["revision"]}).json()["data"]
    first = approve(client, repaired).json()["data"]
    version = first["version_id"]
    scope = {"version_id": version, "item_id": "item-circle"}
    audio = variant(client, version)
    patient = call(client, "GET", "/patient/plan", "patient").json()["data"]
    assert patient["items"][0]["explanation_variants"][0]["audio_asset_id"] == audio

    choice = {**scope, "dimension": "quantity", "language": "ta"}
    task = call(client, "POST", "/teachback/tasks", "patient", choice).json()["data"]
    wrong = call(client, "POST", "/teachback/attempts", "patient",
                 {"task_id": task["task_id"], "quantity": 2}).json()["data"]
    assert wrong["action"] == "explain" and wrong["variant_id"] == "quantity-first"
    retry = call(client, "POST", "/teachback/tasks", "patient", choice).json()["data"]
    assert retry["task_id"] != task["task_id"]
    passed = call(client, "POST", "/teachback/attempts", "patient",
                  {"task_id": retry["task_id"], "quantity": 1}).json()["data"]
    assert passed["action"] == "passed"

    tag = call(client, "POST", "/packages/enroll", body=scope).json()["data"]["token"]
    slot = {**scope, "occurrence_id": patient["items"][0]["occurrences"][0]}
    bad = call(client, "POST", "/packages/validate", "patient",
               {**slot, "token": "fictional-unenrolled-tag"})
    assert bad.json()["code"] == "UNKNOWN_TAG"
    assert not call(client, "GET", "/caregiver/summary", "caregiver").json()["data"]["reports"]
    proof = call(client, "POST", "/packages/validate", "patient", {**slot, "token": tag}).json()["data"]
    body = {**slot, "validation_id": proof["validation_id"]}
    report = call(client, "POST", "/reports", "patient", body, "fixture-report").json()["data"]
    assert report["event_type"] == "PATIENT_REPORTED"
    assert call(client, "POST", "/reports", "patient", body, "fixture-report").json()["data"] == report

    updated = copy.deepcopy(BASE)
    updated["items"][0]["quantity"] = 2
    second = approve(client, draft(client, updated), version).json()["data"]["version_id"]
    changes = call(client, "GET", f"/plans/{second}/changes", "patient").json()["data"]["changes"]
    assert changes == [{"item_id": "item-circle", "kind": "changed", "dimensions": ["quantity"]}]
    assert call(client, "POST", "/reports", "patient", body, "fixture-stale").json()["code"] == "VERSION_CONFLICT"
    fresh = call(client, "POST", "/teachback/tasks", "patient",
                 {**choice, "version_id": second}).json()["data"]
    assert fresh["attempt_number"] == 1
    summary = call(client, "GET", "/caregiver/summary", "caregiver").json()["data"]
    assert summary["reports"] == [report]
    assert summary["comprehension_status"] == "not_assessed"
