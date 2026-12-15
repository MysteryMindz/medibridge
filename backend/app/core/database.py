import sqlite3
from contextlib import contextmanager
from pathlib import Path


class Database:
    def __init__(self, path):
        self.path = str(path)
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with self.transaction() as db:
            db.executescript('''
            CREATE TABLE IF NOT EXISTS pharmacists (email TEXT PRIMARY KEY, actor TEXT UNIQUE NOT NULL, home TEXT UNIQUE NOT NULL, salt BLOB NOT NULL, verifier BLOB NOT NULL);
            CREATE TABLE IF NOT EXISTS demo_profiles (patient TEXT PRIMARY KEY, owner TEXT NOT NULL, home TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS paired_devices (digest BLOB PRIMARY KEY, patient TEXT NOT NULL, expires REAL NOT NULL);
            CREATE TABLE IF NOT EXISTS appearance_references (binding TEXT PRIMARY KEY, revision TEXT NOT NULL, fingerprint TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS appearance_checks (validation TEXT PRIMARY KEY, revision TEXT NOT NULL, consistent INTEGER NOT NULL);
            CREATE TABLE IF NOT EXISTS assets (id TEXT PRIMARY KEY, patient TEXT NOT NULL, mime TEXT NOT NULL, data BLOB NOT NULL, hash TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS variants (id TEXT PRIMARY KEY, patient TEXT NOT NULL, version TEXT NOT NULL, item TEXT NOT NULL, dimension TEXT NOT NULL, language TEXT NOT NULL, audio TEXT NOT NULL, approved INTEGER NOT NULL, data TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS tasks (id TEXT PRIMARY KEY, patient TEXT NOT NULL, version TEXT NOT NULL, item TEXT NOT NULL, dimension TEXT NOT NULL, public TEXT NOT NULL, expected TEXT NOT NULL, at TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS attempts (task TEXT PRIMARY KEY, patient TEXT NOT NULL, version TEXT NOT NULL, item TEXT NOT NULL, dimension TEXT NOT NULL, submitted TEXT NOT NULL, result TEXT NOT NULL, at TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS help_requests (id TEXT PRIMARY KEY, patient TEXT NOT NULL, version TEXT NOT NULL, data TEXT NOT NULL, at TEXT NOT NULL, resolved TEXT);
            CREATE TABLE IF NOT EXISTS drafts (id TEXT PRIMARY KEY, patient TEXT NOT NULL, revision INTEGER NOT NULL, approved INTEGER NOT NULL DEFAULT 0, data TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS plans (id TEXT PRIMARY KEY, patient TEXT NOT NULL, data TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS active (patient TEXT PRIMARY KEY, version TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS bindings (id TEXT PRIMARY KEY, token_hash TEXT UNIQUE NOT NULL, patient TEXT NOT NULL, version TEXT NOT NULL, item TEXT NOT NULL, revoked INTEGER NOT NULL DEFAULT 0);
            CREATE TABLE IF NOT EXISTS validations (id TEXT PRIMARY KEY, binding TEXT NOT NULL, patient TEXT NOT NULL, version TEXT NOT NULL, item TEXT NOT NULL, occurrence TEXT NOT NULL, expires REAL NOT NULL);
            CREATE TABLE IF NOT EXISTS reports (id TEXT PRIMARY KEY, patient TEXT NOT NULL, version TEXT NOT NULL, item TEXT NOT NULL, occurrence TEXT NOT NULL, data TEXT NOT NULL, UNIQUE(patient,version,item,occurrence));
            CREATE TABLE IF NOT EXISTS idempotency (patient TEXT NOT NULL, key TEXT NOT NULL, payload TEXT NOT NULL, report TEXT NOT NULL, PRIMARY KEY(patient,key));
            CREATE TABLE IF NOT EXISTS events (id INTEGER PRIMARY KEY AUTOINCREMENT, patient TEXT NOT NULL, kind TEXT NOT NULL, ref TEXT NOT NULL, at TEXT NOT NULL);
            ''')
            if "actor" not in {row["name"] for row in db.execute("PRAGMA table_info(events)")}:
                db.execute("ALTER TABLE events ADD COLUMN actor TEXT NOT NULL DEFAULT 'legacy'")


    @contextmanager
    def transaction(self):
        db = sqlite3.connect(self.path, timeout=15)
        db.row_factory = sqlite3.Row
        try:
            db.execute('PRAGMA foreign_keys=ON')
            db.execute('BEGIN IMMEDIATE')
            yield db
            db.commit()
        except BaseException:
            db.rollback()
            raise
        finally:
            db.close()
