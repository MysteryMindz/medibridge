"""Offline, fictional-only rehearsal setup. Never resets an existing database.

python scripts/rehearse.py check
python scripts/rehearse.py prepare                 # new ignored .local directory
python scripts/rehearse.py serve <directory>       # loopback, providers disabled
python scripts/rehearse.py backup <directory>      # new consistent SQLite copy
"""
from __future__ import annotations

import argparse
from contextlib import closing
from datetime import datetime, timezone
from html.parser import HTMLParser
import importlib.util
import json
import os
from pathlib import Path
import secrets
import sqlite3
import subprocess
import sys
import time
from urllib.parse import urlsplit, unquote

ROOT = Path(__file__).resolve().parents[1]
MARKER = ".medibridge-fictional-rehearsal.json"
PROVIDER_KEYS = (
    "MEDIBRIDGE_GEMINI_API_KEY", "GEMINI_API_KEY", "MEDIBRIDGE_GEMINI_MODEL",
    "MEDIBRIDGE_REVIEWED_SELECTOR", "ELEVENLABS_API_KEY", "MEDIBRIDGE_ELEVENLABS_API_KEY", "ADAPTION_API_KEY",
)


class AssetReferences(HTMLParser):
    def __init__(self):
        super().__init__()
        self.paths: list[str] = []

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag == "script" and values.get("src"):
            self.paths.append(values["src"])
        if tag == "link" and values.get("rel") in ("stylesheet", "modulepreload") and values.get("href"):
            self.paths.append(values["href"])


def check_build(root: Path = ROOT) -> list[str]:
    dist = root / "frontend" / "dist"
    index = dist / "index.html"
    if not index.is_file():
        return ["Frontend build missing. Run npm ci, then npm run build."]
    parser = AssetReferences()
    parser.feed(index.read_text(encoding="utf-8"))
    errors = []
    if not parser.paths:
        errors.append("Frontend index has no script or stylesheet references; rebuild it.")
    for reference in parser.paths:
        parts = urlsplit(reference)
        if parts.scheme or parts.netloc:
            errors.append("Frontend references a remote asset; offline rehearsal is not self-contained.")
            continue
        target = (dist / unquote(parts.path).lstrip("/")).resolve()
        if not target.is_relative_to(dist.resolve()) or not target.is_file():
            errors.append("Frontend references a missing or unsafe local asset; rebuild it.")
    return errors


def preflight(root: Path = ROOT) -> list[str]:
    errors = check_build(root)
    for name in ("fastapi", "uvicorn", "httpx", "pydantic", "PIL", "qrcode"):
        if importlib.util.find_spec(name) is None:
            errors.append(f"Missing Python dependency {name}. Activate the venv and install requirements.txt.")
    return errors


def new_directory(value: str | None, root: Path = ROOT) -> Path:
    target = Path(value).expanduser() if value else root / ".local" / ("rehearsal-" + secrets.token_hex(6))
    target = target.resolve()
    if target.is_relative_to(root.resolve()) and not target.is_relative_to((root / ".local").resolve()):
        raise ValueError("Inside the repository, rehearsal data must be under ignored .local/.")
    if target.exists():
        raise ValueError("Directory already exists. Choose a NEW directory; nothing was reset.")
    return target


def prepare(value: str | None, root: Path = ROOT, *, snapshot: sqlite3.Connection | None = None) -> Path:
    target = new_directory(value, root)
    target.mkdir(parents=True, mode=0o700, exist_ok=False)
    # This module initializes only the explicitly selected empty fictional DB.
    sys.path.insert(0, str(root / "backend"))
    from app.core.database import Database
    Database(target / "medibridge.db")
    if snapshot is not None:
        with closing(sqlite3.connect(target / "medibridge.db")) as dst:
            schema = "SELECT type,name,sql FROM sqlite_master WHERE name NOT LIKE 'sqlite_%' ORDER BY type,name"
            if snapshot.execute(schema).fetchall() != dst.execute(schema).fetchall():
                raise ValueError("Backup schema differs from this build. No rehearsal credentials issued.")
            snapshot.backup(dst)
            if dst.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
                raise ValueError("Restored database failed integrity check.")
    sessions = {secrets.token_urlsafe(32): {"role": role, "patient_id": "demo-patient", "actor": "demo-" + role}
                for role in ("reviewer", "patient", "caregiver")}
    with (target / "sessions.json").open("x", encoding="utf-8") as output:
        json.dump(sessions, output, indent=2)
    (target / "sessions.json").chmod(0o600)
    (target / "medibridge.db").chmod(0o600)
    with (target / MARKER).open("x", encoding="utf-8") as output:
        json.dump({"format": 1, "fictional_only": True, "created_at": datetime.now(timezone.utc).isoformat()}, output)
    return target


def rehearsal_directory(value: str) -> Path:
    target = Path(value).expanduser().resolve()
    for filename in (MARKER, "sessions.json", "medibridge.db"):
        path = target / filename
        if path.is_symlink() or not path.is_file():
            raise ValueError("Not a complete isolated rehearsal directory. Use prepare with a NEW directory.")
    marker = json.loads((target / MARKER).read_text(encoding="utf-8"))
    if marker.get("format") != 1 or marker.get("fictional_only") is not True:
        raise ValueError("Directory is not marked as this tool's fictional rehearsal.")
    sessions = json.loads((target / "sessions.json").read_text(encoding="utf-8"))
    if not isinstance(sessions, dict) or len(sessions) != 3 or {v.get("role") for v in sessions.values() if isinstance(v, dict)} != {"reviewer", "patient", "caregiver"}:
        raise ValueError("Rehearsal sessions are invalid; prepare a new directory.")
    if any(not isinstance(k, str) or len(k) < 32 or not isinstance(v, dict) or v.get("patient_id") != "demo-patient" for k, v in sessions.items()):
        raise ValueError("Rehearsal sessions are invalid; prepare a new directory.")
    return target


def backup(value: str) -> Path:
    target = rehearsal_directory(value)
    output = target / ("backup-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S") + "-" + secrets.token_hex(4) + ".db")
    # Exclusive creation prevents accidental overwrite, even on name collision.
    fd = os.open(output, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    os.close(fd)
    try:
        with closing(sqlite3.connect((target / "medibridge.db").as_uri() + "?mode=ro", uri=True)) as src, closing(sqlite3.connect(output)) as dst:
            deadline = time.monotonic() + 10
            def progress(status, remaining, total):
                if time.monotonic() > deadline:
                    raise ValueError("Backup exceeded 10 seconds; stop the rehearsal server and retry.")
            src.backup(dst, pages=128, progress=progress, sleep=0.1)
            if dst.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                raise ValueError("Backup integrity check failed.")
    except Exception:
        output.unlink(missing_ok=True)
        raise
    return output


def serve(value: str, port: int, root: Path = ROOT) -> int:
    target = rehearsal_directory(value)
    errors = preflight(root)
    if errors:
        raise ValueError("\n".join(errors))
    env = dict(os.environ)
    for key in PROVIDER_KEYS:
        env.pop(key, None)
    env["MEDIBRIDGE_DATA_DIR"] = str(target)
    print("Serving fictional manual/rules rehearsal on loopback; provider keys disabled.", flush=True)
    print("Open the reviewer, patient, and caregiver routes using their own credentials.", flush=True)
    return subprocess.call([sys.executable, str(root / "scripts" / "serve.py"), "--host", "127.0.0.1", "--port", str(port)], cwd=root, env=env)


def restore(filename: str, destination: str) -> Path:
    source = Path(filename).expanduser()
    if source.is_symlink() or not source.is_file() or not source.match("backup-*.db"):
        raise ValueError("Select a regular backup file created by the rehearsal tool.")
    marker = source.parent / MARKER
    if marker.is_symlink() or not marker.is_file():
        raise ValueError("Missing fictional rehearsal marker.")
    info = json.loads(marker.read_text(encoding="utf-8"))
    if not isinstance(info, dict) or info.get("format") != 1 or info.get("fictional_only") is not True:
        raise ValueError("Invalid rehearsal marker.")
    with closing(sqlite3.connect(source.resolve().as_uri() + "?mode=ro", uri=True)) as src:
        src.execute("PRAGMA trusted_schema=OFF")
        src.execute("BEGIN")
        if src.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
            raise ValueError("Backup failed integrity check.")
        return prepare(destination, snapshot=src)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check", help="Read-only check of dependencies and built assets")
    p = sub.add_parser("prepare", help="Create NEW isolated fictional session data; never overwrite")
    p.add_argument("directory", nargs="?")
    p = sub.add_parser("serve", help="Loopback only, using a prepared rehearsal directory")
    p.add_argument("directory")
    p.add_argument("--port", type=int, default=8000)
    p = sub.add_parser("backup", help="Create a new backup in a prepared rehearsal directory")
    p.add_argument("directory")
    p = sub.add_parser("restore", help="Recover a fictional backup into a NEW directory with fresh sessions")
    p.add_argument("filename")
    p.add_argument("destination")
    args = parser.parse_args(argv)
    try:
        if args.command == "check":
            errors = preflight()
            for error in errors:
                print(error, file=sys.stderr)
            if errors:
                return 1
            print("Offline preflight passed: dependencies and frontend assets present. No live provider or phone test claimed.")
        elif args.command == "prepare":
            target = prepare(args.directory)
            print("New fictional rehearsal directory:", target)
            print("Read sessions.json locally for role credentials. Values are never printed; do not share or commit that file.")
            print("Next: python scripts/rehearse.py serve <that-directory>")
        elif args.command == "restore":
            print("Recovered with new local credentials:", restore(args.filename, args.destination))
        elif args.command == "backup":
            print("Consistent backup created:", backup(args.directory).name)
        else:
            if not 1024 <= args.port <= 65535:
                raise ValueError("Choose an unprivileged port from 1024 to 65535.")
            return serve(args.directory, args.port)
        return 0
    except (ValueError, OSError, sqlite3.Error) as exc:
        print("Rehearsal stopped: " + str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
