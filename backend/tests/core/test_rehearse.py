"""Offline rehearsal tooling: isolated fictional data, no provider calls."""
import importlib.util
import json
from pathlib import Path
import sqlite3
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location("rehearse", ROOT / "scripts" / "rehearse.py")
rehearse = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rehearse)


def test_prepare_and_backup_never_reset_or_print_credentials(tmp_path, capsys):
    target = tmp_path / "isolated"
    assert rehearse.main(["prepare", str(target)]) == 0
    sessions = json.loads((target / "sessions.json").read_text())
    assert {v["role"] for v in sessions.values()} == {"reviewer", "patient", "caregiver"}
    output = capsys.readouterr()
    assert all(key not in output.out + output.err for key in sessions)
    with sqlite3.connect(target / "medibridge.db") as db:
        db.execute("INSERT INTO events(kind,ref,at,patient,actor) VALUES ('FICTIONAL_TEST','test','test','demo-patient','test')")
    before = (target / "sessions.json").read_bytes()
    assert rehearse.main(["prepare", str(target)]) == 1
    assert (target / "sessions.json").read_bytes() == before
    first, second = rehearse.backup(str(target)), rehearse.backup(str(target))
    assert first != second
    for backup in (first, second):
        with sqlite3.connect(backup) as db:
            assert db.execute("SELECT count(*) FROM events").fetchone()[0] == 1
    assert rehearse.main(["backup", str(tmp_path / "missing")]) == 1


def test_refuses_credentials_outside_ignored_repo_area(tmp_path):
    with pytest.raises(ValueError, match="ignored"):
        rehearse.new_directory(str(tmp_path / "tracked-data"), tmp_path)
    assert rehearse.new_directory(str(tmp_path / ".local" / "demo"), tmp_path).name == "demo"


def test_preflight_reports_missing_remote_and_escaping_assets(tmp_path):
    assert "missing" in rehearse.check_build(tmp_path)[0]
    dist = tmp_path / "frontend" / "dist"
    dist.mkdir(parents=True)
    (dist / "index.html").write_text('<script src="/assets/app.js"></script>')
    assert rehearse.check_build(tmp_path)
    (dist / "assets").mkdir()
    (dist / "assets" / "app.js").write_text('// fixture')
    assert rehearse.check_build(tmp_path) == []
    (dist / "index.html").write_text('<script src="https://example.invalid/app.js"></script>')
    assert "remote" in rehearse.check_build(tmp_path)[0]
    (dist / "index.html").write_text('<script src="../../outside.js"></script>')
    assert "unsafe" in rehearse.check_build(tmp_path)[0]


def test_rehearsal_rejects_unmarked_or_modified_sessions(tmp_path):
    target = rehearse.prepare(str(tmp_path / "isolated"))
    (target / rehearse.MARKER).unlink()
    with pytest.raises(ValueError, match="complete"):
        rehearse.rehearsal_directory(str(target))
    (target / rehearse.MARKER).write_text('{"format":1,"fictional_only":true}')
    sessions = json.loads((target / "sessions.json").read_text())
    next(iter(sessions.values()))["patient_id"] = "not-the-fictional-patient"
    (target / "sessions.json").write_text(json.dumps(sessions))
    with pytest.raises(ValueError, match="invalid"):
        rehearse.rehearsal_directory(str(target))


def test_serve_pins_loopback_and_removes_provider_keys(tmp_path, monkeypatch):
    target = rehearse.prepare(str(tmp_path / "isolated"))
    monkeypatch.setattr(rehearse, "preflight", lambda root: [])
    for key in rehearse.PROVIDER_KEYS:
        monkeypatch.setenv(key, "not-a-real-secret")
    seen = {}
    def fake_call(command, **kwargs):
        seen.update(command=command, **kwargs)
        return 0
    monkeypatch.setattr(rehearse.subprocess, "call", fake_call)
    assert rehearse.serve(str(target), 8767) == 0
    assert seen["command"][-4:] == ["--host", "127.0.0.1", "--port", "8767"]
    assert all(key not in seen["env"] for key in rehearse.PROVIDER_KEYS)
    assert seen["env"]["MEDIBRIDGE_DATA_DIR"] == str(target)


def test_cli_prepare_and_backup_fresh_directory(tmp_path):
    target = tmp_path / "cli"
    for command in (["prepare", str(target)], ["backup", str(target)]):
        result = subprocess.run([sys.executable, str(ROOT / "scripts" / "rehearse.py"), *command], capture_output=True, text=True)
        assert result.returncode == 0, result.stderr
    assert len(list(target.glob("backup-*.db"))) == 1


def test_recovery_fresh_credentials_without_original_database(tmp_path):
    original = rehearse.prepare(str(tmp_path / "demo"))
    tokens = json.loads((original / "sessions.json").read_text())
    with sqlite3.connect(original / "medibridge.db") as db:
        db.execute("INSERT INTO events(kind,ref,at,patient,actor) VALUES ('TEST','x','x','demo-patient','x')")
    db.close()
    saved = rehearse.backup(str(original))
    (original / "medibridge.db").rename(original / "offline.db")
    recovered = rehearse.restore(str(saved), str(tmp_path / "recovered"))
    assert rehearse.rehearsal_directory(str(recovered)) == recovered
    assert set(tokens).isdisjoint(json.loads((recovered / "sessions.json").read_text()))
    with sqlite3.connect(recovered / "medibridge.db") as db:
        assert db.execute("SELECT kind FROM events").fetchall() == [("TEST",)]
    with pytest.raises(ValueError, match="already exists"):
        rehearse.restore(str(saved), str(recovered))
    invalid = original / "backup-invalid.db"
    invalid.touch()
    bad = tmp_path / "invalid"
    assert rehearse.main(["restore", str(invalid), str(bad)]) == 1
    assert not (bad / rehearse.MARKER).exists()
