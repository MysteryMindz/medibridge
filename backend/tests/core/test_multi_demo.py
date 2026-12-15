"""A second enrolled medicine must never validate or report for the first."""
from datetime import datetime, timezone
from pathlib import Path
import runpy

from PIL import Image
import qrcode

from test_workflow import client, call


def test_two_item_rehearsal(client, tmp_path, monkeypatch):
    seed = runpy.run_path(str(Path(__file__).resolve().parents[3] / "tests/e2e/seed_multi.py"))
    tags = []
    make = qrcode.make

    def capture_png(payload, **kwargs):
        if not kwargs:
            tags.append(payload)
        return make(payload, **kwargs)

    monkeypatch.setattr(qrcode, "make", capture_png)
    # UTC evening is already the following calendar day in India.
    seed["populate"](client, "reviewer", tmp_path, datetime(2026, 12, 14, 20, tzinfo=timezone.utc))
    assert len(set(tags)) == 2
    for symbol in ("circle", "square"):
        with Image.open(tmp_path / f"qr-{symbol}.png") as image:
            assert image.format == "PNG"
            image.verify()

    def post(path, body, key=None):
        return call(client, "POST", path, "patient", body, key).json()

    def summary():
        return call(client, "GET", "/caregiver/summary", "caregiver").json()["data"]

    plan = call(client, "GET", "/patient/plan", "patient").json()["data"]
    items = plan["items"]
    assert [(i["symbol"], i["quantity"], i["occurrences"]) for i in items] == [
        ("circle", 1, ["2026-12-15T08:00"]), ("square", 2, ["2026-12-15T20:00"])]
    scopes = [dict(version_id=plan["version_id"], item_id=i["item_id"]) for i in items]
    slots = [{**scope, "occurrence_id": item["occurrences"][0]} for scope, item in zip(scopes, items)]

    for i, answer, number, correct in [(0, 2, 1, False), (1, 2, 1, True), (0, 1, 2, True)]:
        task = post("/teachback/tasks", {**scopes[i], "dimension": "quantity", "language": "en"})["data"]
        assert task["attempt_number"] == number
        result = post("/teachback/attempts", {"task_id": task["task_id"], "quantity": answer})["data"]
        assert result["correct"] is correct

    reports = []
    for i in range(2):
        other = 1 - i
        mismatch = post("/packages/validate", {**slots[i], "token": tags[other]})
        assert mismatch["code"] == "WRONG_PACKAGE"
        bad_slot = {**slots[i], "occurrence_id": slots[other]["occurrence_id"], "token": tags[i]}
        assert post("/packages/validate", bad_slot)["code"] == "INVALID_OCCURRENCE"
        proof = post("/packages/validate", {**slots[i], "token": tags[i]})["data"]["validation_id"]
        wrong = post("/reports", {**slots[other], "validation_id": proof}, f"wrong-{i}")
        assert wrong["code"] == "WRONG_PACKAGE"
        assert summary()["reports"] == reports
        body = {**slots[i], "validation_id": proof}
        report = post("/reports", body, f"report-{i}")["data"]
        assert report["event_type"] == "PATIENT_REPORTED"
        assert report["item_id"] == items[i]["item_id"]
        assert post("/reports", body, f"report-{i}")["data"] == report
        reports.append(report)
    assert summary()["reports"] == reports
