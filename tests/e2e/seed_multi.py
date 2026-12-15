"""New fictional two-item rehearsal. Never overwrite an existing directory.

python tests/e2e/seed_multi.py .local/multi-demo
python scripts/rehearse.py serve .local/multi-demo --port 8038

Use the generated local sessions.json. This exercises a simulated reviewer
approval on fictional data only. Audio is intentionally absent.
"""
import argparse
from datetime import datetime
import json
import os
from pathlib import Path
import sys
from zoneinfo import ZoneInfo

import qrcode
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[2]


def fictional_draft(now):
    day = now.astimezone(ZoneInfo("Asia/Kolkata")).date().isoformat()
    draft = json.loads((ROOT / "contracts/fixtures/complete-draft.json").read_text())
    circle = draft["items"][0]
    circle.update(start_date=day, end_date=day, times=["08:00"], quantity=1,
                  form="capsule", unit="capsule")
    draft["items"].append({
        **circle, "item_id": "item-square", "symbol": "square",
        "quantity": 2, "times": ["20:00"], "medicine": "Fictional medicine B",
        "evidence": "Fictional exercise card A, line 2",
    })
    return draft


def populate(client, reviewer, target, now):
    def post(path, body):
        response = client.post("/api/v1" + path, json=body,
                               headers={"Authorization": "Bearer " + reviewer})
        if response.status_code != 200:
            raise RuntimeError(f"Fictional setup failed at {path} ({response.status_code})")
        return response.json()["data"]

    draft = post("/drafts", fictional_draft(now))
    plan = post(f"/drafts/{draft['id']}/approve",
                {"expected_revision": draft["revision"], "confirmed": True})
    for item in plan["items"]:
        tag = post("/packages/enroll", {"version_id": plan["version_id"], "item_id": item["item_id"]})
        with (target / f"qr-{item['symbol']}.png").open("xb") as image:
            qrcode.make(tag["token"]).save(image, format="PNG")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory")
    args = parser.parse_args()
    sys.path.insert(0, str(ROOT / "scripts"))
    from rehearse import prepare, PROVIDER_KEYS
    for key in PROVIDER_KEYS:
        os.environ.pop(key, None)
    target = prepare(args.directory)
    os.environ["MEDIBRIDGE_DATA_DIR"] = str(target)
    from app.main import create_app
    sessions = json.loads((target / "sessions.json").read_text())
    reviewer = next(key for key, value in sessions.items() if value["role"] == "reviewer")
    with TestClient(create_app(target / "medibridge.db", sessions)) as client:
        populate(client, reviewer, target, datetime.now(ZoneInfo("Asia/Kolkata")))
    print("Fictional two-item rehearsal ready. Keep sessions.json and both package images private.")
    print("Directory:", target)


if __name__ == "__main__":
    main()
