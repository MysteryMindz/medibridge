import importlib.util
import json
from pathlib import Path
import pytest
from app.providers.audio import AudioRequest

ROOT = Path(__file__).resolve().parents[3]
PACK = ROOT / "assets/audio/recording-pack"
SPEC = importlib.util.spec_from_file_location("recording_pack", PACK / "prepare.py")
m = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(m)


def test_pack_matches_fictional_contract_and_distinct_scaffolds(tmp_path):
    pack = json.loads((PACK / "cues.json").read_text(encoding="utf-8"))
    item = json.loads((ROOT / pack["scenario"]).read_text(encoding="utf-8"))["items"][0]
    assert pack["status"] == "unreviewed_draft"
    assert (pack["item_id"], pack["fixture_values"]) == (item["item_id"],
        {"symbol": item["symbol"], "quantity": item["quantity"], "time": item["times"][0]})
    output = tmp_path / "new"
    index = m.prepare("fictional-v1", output)
    assert len(index) == 6
    for cue in pack["cues"]:
        request = AudioRequest(**json.loads((output / (cue["key"] + ".request.json")).read_text(encoding="utf-8")))
        request.validate()
        assert request.script == cue["script"] and cue["english"]
    for dimension in ["package", "quantity", "time"]:
        cues = [c for c in pack["cues"] if c["dimension"] == dimension]
        assert len(cues) == 2 and cues[0]["script"] != cues[1]["script"]
        assert cues[0]["strategy"] != cues[1]["strategy"]
        assert sorted(c["key"] for c in cues) == [f"{dimension}-01-base", f"{dimension}-02-retry"]
    assert all(i["review_status"] == "pending" for i in index)
    assert not list(output.glob("*.wav"))
    with pytest.raises(FileExistsError):
        m.prepare("fictional-v1", output)


def test_invalid_scope_creates_nothing(tmp_path):
    output = tmp_path / "new"
    with pytest.raises(ValueError):
        m.prepare("../not-a-version", output)
    assert not output.exists()
