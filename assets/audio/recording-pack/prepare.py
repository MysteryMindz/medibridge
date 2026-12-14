"""Offline preparation only: create pending recording requests, never audio or approval."""
import argparse
import json
from pathlib import Path
import re


def prepare(version, output):
    if not re.fullmatch(r"[A-Za-z0-9._-]{1,100}", version):
        raise ValueError("Supply the actual approved fictional version identifier")
    pack = json.loads(Path(__file__).with_name("cues.json").read_text(encoding="utf-8"))
    output.mkdir(parents=False, exist_ok=False)
    index = []
    for cue in pack["cues"]:
        request = dict(script=cue["script"], version_id=version, item_id=pack["item_id"],
            dimension=cue["dimension"], language="ta", voice_id="local", model_id="local-recording")
        path = output / (cue["key"] + ".request.json")
        path.write_text(json.dumps(request, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        index.append(dict(variant_id=f"{version}-{cue['key']}", request=path.name,
                          wav=cue["key"] + ".wav", review_status="pending"))
    (output / "index.json").write_text(json.dumps(index, indent=2) + "\n", encoding="utf-8")
    return index


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", required=True)
    parser.add_argument("--output", type=Path, required=True, help="New private directory; must not already exist")
    args = parser.parse_args()
    prepare(args.version, args.output)
    print("Six UNREVIEWED requests prepared. Record, listen, correct and review before any publication.")


if __name__ == "__main__":
    main()
