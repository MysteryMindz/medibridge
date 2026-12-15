"""Single-process fictional Render demo. No session files, reset or seeding."""
import os
from pathlib import Path
import re
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def role_sessions(env):
    sessions = {}
    for role in ("reviewer", "caregiver", "patient"):
        name = f"MEDIBRIDGE_{role.upper()}_TOKEN"
        value = env.get(name, "")
        if not re.fullmatch(r"[!-~]{32,256}", value) or value in sessions:
            raise ValueError(f"{name} must be a distinct random 32–256 character ASCII secret without spaces")
        sessions[value] = {"role": role, "patient_id": "demo-patient", "actor": "demo-" + role}
    return sessions


def data_directory(env, mount=Path("/var/data")):
    ephemeral = env.get("MEDIBRIDGE_EPHEMERAL_DEMO", "0")
    configured = env.get("MEDIBRIDGE_DATA_DIR")
    if ephemeral == "1" and not configured:
        return Path(tempfile.gettempdir()) / "medibridge-ephemeral-demo"
    if ephemeral != "0" or configured != str(mount / "medibridge") or not mount.is_dir():
        raise ValueError("Attach /var/data and set MEDIBRIDGE_DATA_DIR=/var/data/medibridge, "
                         "or explicitly select an ephemeral demo without MEDIBRIDGE_DATA_DIR")
    return mount / "medibridge"


def application():
    if not (ROOT / "frontend/dist/index.html").is_file():
        raise ValueError("Missing frontend build")
    sessions = role_sessions(os.environ)
    target = data_directory(os.environ)
    if target.is_symlink():
        raise ValueError("Unexpected storage link")
    target.mkdir(mode=0o700, parents=True, exist_ok=True)
    if (target / "sessions.json").exists():
        raise ValueError("Choose a private hosted directory without local credentials")
    os.environ["MEDIBRIDGE_DATA_DIR"] = str(target)
    sys.path.insert(0, str(ROOT / "backend"))
    from app.main import app
    app.state.sessions = sessions
    # Public rehearsals are available only on disposable demo instances.
    showcase = os.environ.get("RENDER_EXTERNAL_HOSTNAME") == "medibridge-cpal.onrender.com"
    app.state.judge_demo = (
        os.environ.get("MEDIBRIDGE_EPHEMERAL_DEMO") == "1"
        and os.environ.get("MEDIBRIDGE_JUDGE_DEMO", "1" if showcase else "0") == "1"
    )
    return app


if __name__ == "__main__":
    import uvicorn
    os.umask(0o077)
    try:
        app = application()
        port = int(os.environ.get("PORT", "10000"))
    except ValueError as exc:
        raise SystemExit(str(exc)) from None
    uvicorn.run(app, host="0.0.0.0", port=port, workers=1, access_log=False)
