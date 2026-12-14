"""Run deterministic selector fixtures only; no provider calls or clinical claims.
From repository root: PYTHONPATH=backend python evaluation/provider_smoke.py
"""
import asyncio
import json
import time
from app.core.ports import SelectionContext
from app.providers.rules import RulesSelector

CASES = [
    ("first-package", "package", ["package-a", "package-b"], [], "package-a"),
    ("retry-quantity", "quantity", ["quantity-a", "quantity-b"], [{"variant_id":"quantity-a"}], "quantity-b"),
    ("missing-time-audio", "time", [], [], None),
    ("used-only", "package", ["package-a"], [{"variant_id":"package-a"}], None),
    ("retry-limit", "quantity", ["quantity-a"], [{}, {}, {}], None),
]

async def evaluate():
    rows=[]
    for name, dimension, allowed, attempts, expected in CASES:
        context=SelectionContext(version_id="fictional-v1",item_id="fictional-i1",
            dimension=dimension,allowed_variant_ids=allowed,attempts=attempts)
        start=time.perf_counter()
        result=await RulesSelector().select(context)
        rows.append({"case":name,"passed":result.variant_id == expected,
            "elapsed_ms":round((time.perf_counter()-start)*1000,4)})
    return {"mode":"offline_rules_fixture", "cases":rows,
        "passed":sum(row["passed"] for row in rows),"attempted":len(rows),
        "live_provider_calls":0,"clinical_or_user_outcomes_measured":False,
        "limitation":"Authored synthetic cases, not an independent held-out benchmark or network latency."}

if __name__ == "__main__":
    report=asyncio.run(evaluate())
    print(json.dumps(report,indent=2))
    raise SystemExit(0 if report["passed"] == report["attempted"] else 1)
