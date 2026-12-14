import pytest
from evaluation.compare_selector import baseline, compare, requests


def test_blind_comparison_and_raw_output():
    rows = list(requests("dev"))
    assert len(rows) == 300
    assert all(set(row) == {"prompt", "prompt_sha256"} for row in rows)
    answers = list(baseline(rows))
    assert compare("dev")["models"] == "unmeasured"
    changed = list(reversed(answers))
    changed[0] = dict(changed[0], output="HELP extra text")
    report = compare("dev", answers, changed)
    assert report["base"]["overall"]["agreement"] == 192
    assert report["tuned_minus_base"]["overall"]["invalid_or_used"] == 1


def test_incomplete_duplicate_and_cross_split_results_rejected():
    answers = list(baseline(requests("dev")))
    for invalid in (None, answers[:-1], answers + answers[:1], list(baseline(requests("test")))):
        with pytest.raises(ValueError):
            compare("dev", answers, invalid)
