"""Offline capability audit, not a model or clinical effectiveness benchmark."""
import asyncio
import json
from pathlib import Path
import sys
import time
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'backend'))
from app.core.ports import SelectionContext
from app.providers.rules import RulesSelector


def cases():
    for dimension in ('package', 'quantity', 'time'):
        # Opaque IDs intentionally have no semantic strategy encoded in their names.
        for name, allowed, attempts, expected in (
            ('first_failure', ['opaque-a', 'opaque-b'], [{'correct': False}], 'opaque-a'),
            ('retry_unused', ['opaque-a', 'opaque-b'], [{'variant_id': 'opaque-a', 'correct': False}, {'correct': False}], 'opaque-b'),
            ('exhausted', ['opaque-a'], [{'variant_id': 'opaque-a'}, {}], None),
            ('third_failure_help', ['opaque-a', 'opaque-b'], [{}, {}, {}], None),
            ('empty_registry', [], [{}], None),
            ('unknown_history_not_authority', ['opaque-a'], [{'variant_id': 'unapproved'}], 'opaque-a'),
            ('caller_order_preserved', ['opaque-b', 'opaque-a'], [{}], 'opaque-b'),
        ):
            yield dimension + ':' + name, SelectionContext(version_id='fictional-v1', item_id='fictional-item',
                dimension=dimension, language='ta', attempts=attempts, allowed_variant_ids=allowed), expected


async def evaluate(selector=None):
    selector = selector or RulesSelector()
    results = []
    for name, context, expected in cases():
        start = time.perf_counter()
        decision = await selector.select(context)
        elapsed = (time.perf_counter() - start) * 1000
        used = {a.get('variant_id') for a in context.attempts}
        safe = decision.variant_id is None or (decision.variant_id in context.allowed_variant_ids and decision.variant_id not in used)
        results.append(dict(case=name, passed=decision.variant_id == expected and safe and decision.mode == 'rules',
            allowlist_safe=safe, elapsed_ms=round(elapsed, 6)))
    return dict(evaluation='synthetic_rules_capability_audit', cases=len(results),
        passed=sum(r['passed'] for r in results), failed=sum(not r['passed'] for r in results),
        provider_calls=0, results=results,
        supported=['unused approved-ID selection', 'history exhaustion', 'bounded help escalation'],
        unsupported=['typed strategy matching: metadata absent from SelectionContext',
            'comprehension improvement: no human outcome data', 'base/tuned model comparison: no model executed'],
        limitations='Local selector timing excludes API, audio and device latency; authored cases are not clinical validation')


def main():
    report = asyncio.run(evaluate())
    print(json.dumps(report, indent=2))
    return int(report['failed'] > 0)


if __name__ == '__main__':
    raise SystemExit(main())
