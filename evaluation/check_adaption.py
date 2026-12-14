"""Read-only Adaption export check. Never uploads, starts jobs, or prints data."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import uuid
import httpx


def compare(rows, prompt, completion):
    source = Path(__file__).with_name("selector_v1") / "train.jsonl"
    expected = Counter((r["prompt"],r["completion"]) for r in map(json.loads,source.read_text().splitlines()))
    actual = Counter((r[prompt],r[completion]) for r in rows)
    return {"rows":sum(actual.values()), "missing":sum((expected-actual).values()),
            "extra_or_changed":sum((actual-expected).values()), "exact":actual==expected}


def inspect(dataset):
    url = "https://api.prod.adaptionlabs.ai/api/v1/datasets/" + str(uuid.UUID(dataset))
    with httpx.Client(headers={"Authorization":"Bearer "+os.environ["ADAPTION_API_KEY"]},
                      trust_env=False,timeout=30,follow_redirects=False) as client:
        response = client.get(url)
        response.raise_for_status()
        info = response.json()
        print("Status",info["status"],"rows",info["row_count"])
        if info["status"] not in {"ready", "succeeded"}:
            return 2
        result = client.get(url+"/download",params={"fileFormat":"jsonl"})
        result.raise_for_status()
        rows = [json.loads(line) for line in result.text.splitlines() if line.strip()]
        if not rows:
            return 1
        print("Columns",sorted(rows[0]))
        matched = False
        for prefix in ("original_", "enhanced_", "adapted_", ""):
            keys = prefix+"prompt",prefix+"completion"
            if all(k in rows[0] for k in keys):
                report = compare(rows,*keys)
                print(keys,report)
                matched |= report["exact"]
        return 0 if matched else 1


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset")
    try:
        raise SystemExit(inspect(parser.parse_args().dataset))
    except httpx.HTTPStatusError as error:
        raise SystemExit(f"Adaption HTTP {error.response.status_code}")
    except (httpx.HTTPError,KeyError,ValueError,TypeError):
        raise SystemExit("Check access and export format. No match verified.")
