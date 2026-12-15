"""Create an individual fictional rehearsal reviewer without shell password arguments."""
import os
import sqlite3
import sys
from getpass import getpass
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "backend"))
from app.core.database import Database
from app.core.pharmacists import provision

if __name__ == "__main__":
    if not sys.stdin.isatty():
        sys.exit("Run in an interactive terminal.")
    path = Path(os.environ.get("MEDIBRIDGE_DATA_DIR", root / ".local")) / "medibridge.db"
    email = input("Fictional pharmacist email: ")
    password = getpass("Password (12-256 characters): ")
    if password != getpass("Repeat password: "):
        sys.exit("Passwords differ.")
    try:
        provision(Database(path), email, password)
    except sqlite3.IntegrityError:
        sys.exit("Account already exists.")
    except ValueError as exc:
        sys.exit(str(exc))
    print("Created a separate fictional reviewer workspace.")
