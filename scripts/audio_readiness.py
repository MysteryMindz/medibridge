"""Build a local listening worksheet for today's matching fictional item. Never publish."""
import argparse
from contextlib import closing
from datetime import datetime
from html import escape
import json
from pathlib import Path
import sqlite3
import sys
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from app.providers.audio import AudioRequest, candidate_manifest

EXPECTED = dict(item_id="item-circle", medicine="Fictional medicine A", form="tablet",
                quantity=1, unit="tablet", times=["08:00"], food_instruction="after", symbol="circle")


def active(database):
    with closing(sqlite3.connect(database.resolve().as_uri()+"?mode=ro", uri=True)) as db:
        row = db.execute("""SELECT p.id,p.data FROM plans p JOIN active a
            ON a.version=p.id AND a.patient=p.patient WHERE p.patient='demo-patient'""").fetchone()
    if not row:
        raise ValueError("No active fictional plan")
    plan = json.loads(row[1])
    if row[0] != plan["version_id"]:
        raise ValueError("Plan version mismatch")
    return plan


def scoped_item(plan):
    if plan["patient_id"] != "demo-patient" or plan.get("unresolved_flags") or not plan.get("approved_at"):
        raise ValueError("An approved fictional plan is required")
    items = [i for i in plan["items"] if i["item_id"] == EXPECTED["item_id"]]
    if len(items) != 1 or any(items[0].get(k) != v for k, v in EXPECTED.items()):
        raise ValueError("Cue scope differs from the fictional circle exercise")
    return items[0]


def check(source, current, today):
    original = json.loads((source/"fictional-approved-plan.json").read_bytes())
    scoped_item(original)
    item = scoped_item(current)
    if not item["start_date"] <= today <= item["end_date"]:
        raise ValueError("Circle exercise is outside its date range")
    clips = {}
    for lang in ("en", "ta"):
        for dimension in ("quantity", "package", "time"):
            for purpose in ("01-base", "02-retry"):
                name = f"{lang}-{dimension}-{purpose}"
                directory = source/name
                pending = json.loads((directory/"pending.json").read_bytes())
                audio = directory/"candidate.wav"
                if audio.stat().st_size > 8*1024*1024:
                    raise ValueError("Oversized WAV")
                wav = audio.read_bytes()
                def request(version):
                    return AudioRequest(pending["script"], version, item["item_id"], dimension, lang,
                                        pending["voice_id"], pending["model_id"])
                def manifest(version):
                    return candidate_manifest(request(version), wav, source=pending["source"])
                expected = manifest(original["version_id"])
                if any(pending[k] != v for k,v in expected.items()):
                    raise ValueError(f"Scope, hash or pending status mismatch for {name}")
                if any(m["audio_sha256"] == expected["audio_sha256"] for m,_ in clips.values()):
                    raise ValueError(f"Repeated candidate audio for {name}")
                updated = manifest(current["version_id"])
                updated["original_version_id"] = original["version_id"]
                updated["original_cache_key"] = expected["cache_key"]
                clips[name] = updated, wav
    return clips


def write_pack(output, clips, version):
    output.mkdir(exist_ok=False, parents=True)
    page = ["""<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
    <meta http-equiv="Content-Security-Policy" content="default-src 'none'; media-src 'self' file:; style-src 'unsafe-inline'">
    <title>Fictional cue review</title><style>body{max-width:44rem;margin:auto;padding:2rem;font:18px/1.6 system-ui;color:#123f36}
    article{border-top:1px solid #abc;padding:1rem 0}audio{width:100%}</style>
    <h1>Pending listening review</h1><p>Fictional circle exercise only. One tablet, 08:00, after food.
    Clips teach individual practice tasks. They do not cover food or other items.</p>
    <p>Listen to each WAV. Check pronunciation, meaning, language, quantity, clock and retry controls.
    Reject unclear clips. Record reviewer and date separately. No audio is approved here.
    Recheck the version and use the reviewer workspace to publish each reviewed WAV with its transcript.</p>""",
    "<p>Plan version " + escape(version) + "</p>"]
    for name,(manifest,wav) in clips.items():
        folder = output/name
        folder.mkdir()
        (folder/"candidate.wav").write_bytes(wav)
        (folder/"pending.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf8")
        page.append(f'<article><strong>{name}</strong><p lang="{manifest["language"]}">{escape(manifest["script"])}</p>'
                    f'<audio controls preload="none" src="{name}/candidate.wav"></audio></article>')
    (output/"index.html").write_text("\n".join(page), encoding="utf8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path)
    parser.add_argument("--source", type=Path, default=ROOT/".local/provider-authorized")
    parser.add_argument("--output", type=Path, help="New directory under .local for pending review only")
    args = parser.parse_args()
    plan = active(args.database)
    clips = check(args.source, plan, datetime.now(ZoneInfo("Asia/Kolkata")).date().isoformat())
    if args.output:
        if not args.output.resolve().is_relative_to((ROOT/".local").resolve()):
            parser.error("Output must stay in ignored .local")
        write_pack(args.output, clips, plan["version_id"])
    print(f"{len(clips)} WAVs checked for circle only. All pending. No publication.")
