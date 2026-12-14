"""Prepare label-free requests and compare raw model outputs offline."""
import argparse
import hashlib
import json
from pathlib import Path

if __package__:
    from .build_selector import PROMPT, ROOT
    from .score_selector import score
else:
    from build_selector import PROMPT, ROOT
    from score_selector import score


def requests(split):
    for line in (ROOT / f"{split}.jsonl").read_text(encoding="utf8").splitlines():
        prompt = json.loads(line)["prompt"]
        yield {"prompt_sha256": hashlib.sha256(prompt.encode()).hexdigest(), "prompt": prompt}


def baseline(rows, static=False):
    for row in rows:
        context = json.loads(row["prompt"][len(PROMPT):])
        ids = [c["id"] for c in context["candidates"]]
        choices = ids[:1] if static else ids
        answer = next((v for v in choices if v not in context["used"]), "HELP")
        yield {"prompt_sha256": row["prompt_sha256"],
               "output": "HELP" if context["failures"] >= 3 else answer}


def compare(split, base=None, tuned=None):
    if (base is None) != (tuned is None):
        raise ValueError("Supply both base and tuned outputs")
    rows = list(requests(split))
    report = {"split": split, "static": score(baseline(rows, True), split),
              "first_unused": score(baseline(rows), split), "models": "unmeasured"}
    if base is None:
        return report
    for name, answers in (("base", base), ("tuned", tuned)):
        report[name] = score(answers, split)
    report["models"] = "supplied predictions"
    report["tuned_minus_base"] = {
        group: {metric: value - report["base"][group][metric]
                for metric, value in counts.items() if metric != "rows"}
        for group, counts in report["tuned"].items()
    }
    return report


def read_answers(path):
    if path is not None:
        return [json.loads(line) for line in path.read_text(encoding="utf8").splitlines()]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", choices=["dev", "test"], default="dev")
    parser.add_argument("--export", type=Path)
    parser.add_argument("--base", type=Path)
    parser.add_argument("--tuned", type=Path)
    args = parser.parse_args()
    report = compare(args.split, read_answers(args.base), read_answers(args.tuned))
    if args.export:
        with args.export.open("x", encoding="utf8") as out:
            for row in requests(args.split):
                print(json.dumps(row, ensure_ascii=False), file=out)
    print(json.dumps(report, indent=2))
