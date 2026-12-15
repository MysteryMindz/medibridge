"""Build a reviewed decision file from raw predictions without editing any answer."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

if __package__:
    from .build_selector import PROMPT
else:
    from build_selector import PROMPT


def index(rows, field):
    result = {}
    for row in rows:
        key = row["prompt_sha256"]
        if key in result or not isinstance(row[field], str):
            raise ValueError("Duplicate key or invalid field")
        result[key] = row[field]
    return result


def accept(prompts, predictions, choices):
    if predictions.keys() != prompts.keys() or choices.keys() != prompts.keys():
        raise ValueError("Mismatched prompt, prediction or review set")
    answers = {}
    for key, prompt in prompts.items():
        if hashlib.sha256(prompt.encode()).hexdigest() != key or not prompt.startswith(PROMPT):
            raise ValueError("Invalid prompt")
        ctx = json.loads(prompt[len(PROMPT):])
        eligible = {v["id"] for v in ctx["candidates"]} - set(ctx["used"])
        if ctx["failures"] >= 3:
            eligible.clear()
        choice = choices[key]
        if choice == "SKIP":
            continue
        if choice not in eligible | {"HELP"}:
            raise ValueError("Each row needs an eligible ID, HELP or SKIP")
        # Permit one transport line ending only. Raw benchmark files stay untouched.
        raw = predictions[key]
        parsed = raw.removesuffix("\r\n") if raw.endswith("\r\n") else raw.removesuffix("\n")
        if choice == parsed:
            answers[key] = choice
    return answers


def read(path, field):
    return index(map(json.loads, path.read_text(encoding="utf8").splitlines()), field)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("requests", type=Path)
    parser.add_argument("worksheet", type=Path)
    parser.add_argument("--run", type=Path)
    parser.add_argument("--clips", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    prompts = read(args.requests, "prompt")
    if not args.run:
        with args.worksheet.open("x", newline="", encoding="utf8") as dest:
            writer = csv.writer(dest)
            writer.writerow(["prompt_sha256", "prompt", "reviewer_choice"])
            for key, prompt in prompts.items():
                writer.writerow([key, prompt, ""])
        return
    if not args.clips or not args.output:
        parser.error("Provide --clips and --output with --run")
    if not args.output.resolve().is_relative_to((Path(__file__).resolve().parents[1]/".local").resolve()):
        parser.error("Keep the reviewed file in .local")
    with args.worksheet.open(encoding="utf-8-sig", newline="") as source:
        rows = list(csv.DictReader(source))
    if index(rows, "prompt") != prompts:
        parser.error("Worksheet prompts have changed")
    choices = index(rows, "reviewer_choice")
    predictions = read(args.run/"tuned.jsonl", "output")
    answers = accept(prompts, predictions, choices)
    if not answers:
        parser.error("No accepted decisions")
    metadata = json.loads((args.run/"run.json").read_bytes())
    clips = json.loads(args.clips.read_bytes())
    if metadata.get("clips_sha256") != hashlib.sha256(args.clips.read_bytes()).hexdigest():
        parser.error("Clip inventory differs from inference run")
    with args.output.open("x", encoding="utf8") as dest:
        json.dump(dict(reviewed=True, adapter_sha256=metadata["adapter_sha256"],
                       clips=clips, answers=answers), dest, indent=2)
    print(len(answers), "accepted of", len(prompts))


if __name__ == "__main__":
    main()
