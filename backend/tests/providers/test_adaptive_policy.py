import asyncio
import importlib.util
from pathlib import Path
from app.core.ports import SelectionDecision

spec = importlib.util.spec_from_file_location('adaptive_policy', Path(__file__).resolve().parents[3] / 'evaluation/adaptive_policy.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


def test_independent_families_and_current_policy():
    report = asyncio.run(m.evaluate())
    assert report['cases'] == report['passed'] == 21
    assert report['failed'] == report['provider_calls'] == 0
    assert len({name.split(':')[0] for name, _, _ in m.cases()}) == 3
    assert report['unsupported']


def test_audit_catches_unsafe_selector_not_just_runs_it():
    class Unsafe:
        async def select(self, context):
            return SelectionDecision(variant_id='not-approved')
    report = asyncio.run(m.evaluate(Unsafe()))
    assert report['failed'] == 21
    assert not any(r['allowlist_safe'] for r in report['results'])
