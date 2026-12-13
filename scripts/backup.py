"""Create a consistent SQLite backup without overwriting any previous file."""
import os
from pathlib import Path
import sqlite3
from datetime import datetime, timezone

root=Path(__file__).resolve().parents[1]
data=Path(os.environ.get("MEDIBRIDGE_DATA_DIR",str(root/".local"))).resolve()
source=data/"medibridge.db"
if not source.exists(): raise SystemExit("No demo database exists.")
backup=data/("backup-"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")+".db")
if backup.exists(): raise SystemExit("Backup already exists; no overwrite.")
with sqlite3.connect(source) as src, sqlite3.connect(backup) as dst:
    src.backup(dst)
print("Backup created:",backup.name)

