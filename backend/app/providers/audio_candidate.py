"""Prepare a pending manifest for a locally recorded fictional WAV; no API calls.
python -m app.providers.audio_candidate request.json clip.wav candidate.json
"""
import argparse
import json
from pathlib import Path
from .audio import AudioRequest, candidate_manifest


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("request", type=Path)
    parser.add_argument("wav", type=Path)
    parser.add_argument("output", type=Path)
    args=parser.parse_args(argv)
    # Exclusive output prevents silently replacing a human-reviewed manifest.
    request=AudioRequest(**json.loads(args.request.read_text(encoding="utf-8")))
    if args.wav.stat().st_size > 8 * 1024 * 1024:
        raise ValueError("Audio too large")
    manifest=candidate_manifest(request,args.wav.read_bytes(),source="local_recording")
    with args.output.open("x",encoding="utf-8") as output:
        json.dump(manifest,output,ensure_ascii=False,indent=2)
        output.write("\n")
    print("Pending manifest created. Human audio review and authenticated publication remain required.")


if __name__ == "__main__":
    main()
