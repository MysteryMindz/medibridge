"""Prepare anonymous strategy requests for a fictional reviewed clip inventory."""
import argparse
import asyncio
import hashlib
import json
from pathlib import Path
import sqlite3
import sys
from contextlib import closing
from itertools import groupby

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
from app.core.ports import SelectionContext
from app.providers.local_selector import LocalSelector

ERRORS = {
    "quantity": ["one_extra","one_short","several_extra","several_short","empty_selection"],
    "time": ["missing_slot","extra_slot","morning_for_evening","evening_for_morning"],
    "package": [a+"_for_"+b for a in ("circle","square","triangle")
                for b in ("circle","square","triangle") if a != b],
}
STRATEGIES = {"quantity":{"count","group","controls"}, "package":{"outline","corners","locate"},
              "time":{"daypart","sequence","hands"}}


def inventory(path):
    sql = """SELECT v.item, v.dimension, v.language, v.id, a.hash
             FROM variants v JOIN active p ON p.patient=v.patient AND p.version=v.version
             JOIN assets a ON a.id=v.audio AND a.patient=v.patient
             WHERE v.patient='demo-patient' AND v.approved=1 AND a.mime='audio/wav'
             AND v.language IN ('en','ta') ORDER BY v.item,v.dimension,v.language,v.id"""
    with closing(sqlite3.connect(path.resolve().as_uri()+"?mode=ro", uri=True)) as db:
        return db.execute(sql).fetchall()


async def prepare(rows, clips):
    registry = {}
    for clip in clips:
        key = (clip["dimension"],clip["language"],clip["sha256"])
        if key in registry or clip["strategy"] not in STRATEGIES[key[0]] | {"general"}:
            raise ValueError("Duplicate clip or invalid strategy")
        registry[key] = clip["strategy"]
    prompts = {}

    async def capture(text):
        prompts[hashlib.sha256(text.encode()).hexdigest()] = text
        return "HELP"

    selector = LocalSelector(capture, registry)
    for (_, dimension, language), values in groupby(rows, lambda row:row[:3]):
        hashes = {row[3]:row[4] for row in values}
        ordered = sorted(hashes, key=lambda v:not v.endswith("-02-retry"))
        for previous in [None, *ordered]:
            for error in ERRORS[dimension]:
                history = [{"correct":False,"variant_id":previous}] if previous else []
                await selector.select(SelectionContext(version_id="", item_id="", dimension=dimension,
                    language=language, error=error, clip_hashes=hashes,
                    allowed_variant_ids=[v for v in ordered if v != previous],
                    attempts=history + [{"correct":False}]))
    return prompts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--clips", type=Path)
    args = parser.parse_args()
    rows = inventory(args.database)
    if not rows:
        parser.error("No approved English or Tamil clips for the current fictional plan")
    if args.clips:
        clips = json.loads(args.clips.read_text(encoding="utf8"))
        prompts = asyncio.run(prepare(rows, clips))
        if not prompts:
            parser.error("No matching complete strategy inventory")
        with args.output.open("x", encoding="utf8") as dest:
            for key, text in prompts.items():
                print(json.dumps(dict(prompt_sha256=key,prompt=text)),file=dest)
    else:
        keys = sorted({(d,l,h) for _,d,l,_,h in rows})
        with args.output.open("x", encoding="utf8") as dest:
            json.dump([dict(dimension=d,language=l,sha256=h,strategy="") for d,l,h in keys],dest,indent=2)


if __name__ == "__main__":
    main()
