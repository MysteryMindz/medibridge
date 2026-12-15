"""Render settings and fictional hosted authorization. Does not listen on a port."""
import os
from pathlib import Path
import secrets
import subprocess
import sys

import pytest
from scripts.render_start import role_sessions, data_directory

ROOT = Path(__file__).resolve().parents[3]


def credentials():
    return {f"MEDIBRIDGE_{role}_TOKEN": secrets.token_urlsafe(32)
            for role in ("REVIEWER", "PATIENT", "CAREGIVER")}


def test_requires_private_distinct_role_secrets():
    env = credentials()
    assert {s["role"] for s in role_sessions(env).values()} == {"reviewer", "patient", "caregiver"}
    for bad in ("", "short", " "*40, env["MEDIBRIDGE_REVIEWER_TOKEN"]):
        with pytest.raises(ValueError):
            role_sessions({**env, "MEDIBRIDGE_PATIENT_TOKEN": bad})


def test_storage_requires_one_explicit_mode(tmp_path):
    free = {"MEDIBRIDGE_EPHEMERAL_DEMO": "1"}
    disk = {"MEDIBRIDGE_DATA_DIR": str(tmp_path/"medibridge")}
    assert data_directory(free).name == "medibridge-ephemeral-demo"
    assert data_directory(disk, tmp_path) == tmp_path/"medibridge"
    for bad in ({}, {**free, **disk}, {"MEDIBRIDGE_DATA_DIR":"."}):
        with pytest.raises(ValueError):
            data_directory(bad, tmp_path)


def test_hosted_app_uses_only_environment_credentials(tmp_path):
    if not (ROOT/"frontend/dist/index.html").is_file():
        pytest.skip("Run npm run build for hosted smoke test")
    env = {k:v for k,v in os.environ.items() if not k.startswith(("MEDIBRIDGE_", "GEMINI_"))}
    env.update(credentials(), MEDIBRIDGE_EPHEMERAL_DEMO="1", TMP=str(tmp_path),
               TEMP=str(tmp_path), TMPDIR=str(tmp_path))
    code = """
import os
from fastapi.testclient import TestClient
from scripts.render_start import application
with TestClient(application()) as c:
    assert c.get('/api/v1/health').status_code == 200
    for path in ['/', '/reviewer', '/patient', '/caregiver']:
        assert c.get(path).status_code == 200
    assert c.get('/api/v1/session').status_code == 401
    for role in ('reviewer','patient','caregiver'):
        token = os.environ['MEDIBRIDGE_' + role.upper() + '_TOKEN']
        result = c.get('/api/v1/session', headers={'Authorization':'Bearer '+token})
        assert result.json()['data']['role'] == role
"""
    result = subprocess.run([sys.executable, "-c", code], env=env, cwd=ROOT, capture_output=True)
    assert result.returncode == 0, result.stderr.decode(errors="replace")
    assert not list(tmp_path.rglob("sessions.json"))
    assert (tmp_path/"medibridge-ephemeral-demo"/"medibridge.db").is_file()
