"""Publish an explicitly reviewed language from a staged circle worksheet on loopback."""
import argparse
from datetime import datetime
import json
from pathlib import Path
from zoneinfo import ZoneInfo

import httpx
if __package__:
    from .audio_readiness import ROOT, check
else:
    from audio_readiness import ROOT, check


def prepare(source, worksheet, plan, day, language):
    if language not in ("en","ta"):
        raise ValueError("Choose en or ta")
    checked = check(source, plan, day)
    result = []
    for name,(record,wav) in checked.items():
        if record["language"] != language:
            continue
        folder = worksheet/name
        if json.loads((folder/"pending.json").read_bytes()) != record or (folder/"candidate.wav").read_bytes() != wav:
            raise ValueError("Review pack changed. Recheck its scope and audio.")
        suffix = "02-retry" if name.endswith("-02-retry") else "01-base"
        variant = "reviewed-" + record["cache_key"][:24] + "-" + suffix
        fields = {k:record[k] for k in ("item_id","version_id","language","script","dimension")}
        result.append((dict(fields,variant_id=variant,confirmed=True),wav,record["audio_sha256"]))
    if len(result) != 6:
        raise ValueError("Incomplete worksheet")
    return result


def publish(client, batch):
    for fields,wav,digest in batch:
        response = client.post("/assets",content=wav,headers={"Content-Type":"audio/wav"})
        asset = response.raise_for_status().json()["data"]
        if asset["sha256"] != digest:
            raise ValueError("Uploaded audio differs")
        response = client.post("/variants",json={**fields,"audio_asset_id":asset["asset_id"]})
        response.raise_for_status()
        print(fields["language"],fields["dimension"],fields["variant_id"][-8:],"published")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory",type=Path)
    parser.add_argument("--port",type=int,default=8038)
    parser.add_argument("--reviewed-language",choices=["en","ta"],required=True)
    parser.add_argument("--confirm-listened-to-all-six",action="store_true")
    args = parser.parse_args()
    root = args.directory.resolve()
    if not root.is_relative_to((ROOT/".local").resolve()):
        parser.error("Only an ignored local rehearsal is supported")
    sessions = json.loads((root/"sessions.json").read_bytes())
    auth = next(k for k,v in sessions.items() if v["role"]=="reviewer" and v["patient_id"]=="demo-patient")
    with httpx.Client(base_url=f"http://127.0.0.1:{args.port}/api/v1/",trust_env=False,
                      headers={"Authorization":"Bearer "+auth}) as client:
        plan = client.get("/reviewer/plan").raise_for_status().json()["data"]
        today = datetime.now(ZoneInfo("Asia/Kolkata")).date().isoformat()
        batch = prepare(ROOT/".local/provider-authorized",root/"audio-pending",plan,today,args.reviewed_language)
        if args.confirm_listened_to_all_six:
            publish(client,batch)
        else:
            print("Dry run. Six matching recordings. No publication.")


if __name__ == "__main__":
    main()
