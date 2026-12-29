import json
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from .models import Profile

class ProfileStore:
    def __init__(self, path: str | None = None):
        self.path = path or os.environ.get("HR_RESUME_DB", "./hr-resume.sqlite3")
        if self.path != ":memory:": Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS profiles (
                id TEXT PRIMARY KEY, payload_json TEXT NOT NULL,
                created_at TEXT NOT NULL, updated_at TEXT NOT NULL)""")

    def _connect(self):
        db = sqlite3.connect(self.path)
        db.row_factory = sqlite3.Row
        return db

    def save(self, profile: Profile) -> None:
        now = datetime.now(timezone.utc).isoformat()
        payload = json.dumps(profile.model_dump(mode="json"))
        with self._connect() as db:
            db.execute("""INSERT INTO profiles(id,payload_json,created_at,updated_at) VALUES(?,?,?,?)
                ON CONFLICT(id) DO UPDATE SET payload_json=excluded.payload_json, updated_at=excluded.updated_at""",
                (profile.id, payload, now, now))

    def get(self, profile_id: str) -> Profile | None:
        with self._connect() as db:
            row = db.execute("SELECT payload_json FROM profiles WHERE id=?", (profile_id,)).fetchone()
        return Profile.model_validate_json(row["payload_json"]) if row else None
