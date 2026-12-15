from io import BytesIO
import json
import wave

import pytest
from scripts.audio_readiness import EXPECTED, check, write_pack
from app.providers.audio import AudioRequest, candidate_manifest


def plan(version):
    return dict(patient_id="demo-patient", approved_at="2026-12-14", version_id=version,
                items=[dict(EXPECTED, start_date="2026-12-14", end_date="2026-12-15")])


@pytest.fixture
def pack(tmp_path):
    (tmp_path/"fictional-approved-plan.json").write_text(json.dumps(plan("old")))
    n = 0
    for lang in ("en","ta"):
        for kind in ("quantity","time","package"):
            for use in ("01-base","02-retry"):
                n += 1
                folder = tmp_path/f"{lang}-{kind}-{use}"
                folder.mkdir()
                data = BytesIO()
                with wave.open(data,"wb") as f:
                    f.setparams((1,2,8000,0,"NONE",""))
                    f.writeframes(bytes(1600+2*n))
                request = AudioRequest("<exercise>", "old", "item-circle", kind, lang, "voice", "model")
                pending = candidate_manifest(request, data.getvalue(), source="local_recording")
                (folder/"candidate.wav").write_bytes(data.getvalue())
                (folder/"pending.json").write_text(json.dumps(pending))
    return tmp_path


def test_pending_copy_keeps_original_private_and_unapproved(pack):
    clips = check(pack, plan("new"), "2026-12-15")
    assert len(clips) == 12
    for manifest,_ in clips.values():
        assert manifest["review_status"] == "pending" and manifest["reviewer"] is None
        assert manifest["version_id"] == "new" and manifest["original_version_id"] == "old"
        assert manifest["cache_key"] != manifest["original_cache_key"]
    output = pack/"pending"
    write_pack(output, clips, "new")
    assert "&lt;exercise&gt;" in (output/"index.html").read_text()
    with pytest.raises(FileExistsError):
        write_pack(output, clips, "new")
    assert json.loads((pack/"en-time-01-base/pending.json").read_bytes())["version_id"] == "old"


def test_changed_expired_and_tampered_candidates_blocked(pack):
    changed = plan("new")
    changed["items"][0]["quantity"] = 2
    with pytest.raises(ValueError,match="scope"):
        check(pack,changed,"2026-12-15")
    with pytest.raises(ValueError,match="date"):
        check(pack,plan("new"),"2026-12-16")
    path = pack/"ta-time-02-retry/pending.json"
    path.write_text(json.dumps(dict(json.loads(path.read_bytes()),script="changed")))
    with pytest.raises(ValueError,match="mismatch"):
        check(pack,plan("new"),"2026-12-15")
