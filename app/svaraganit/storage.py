"""SQLite persistence with versioned migrations. Databases written by v5.0 upgrade in place."""

from __future__ import annotations

import sqlite3
import threading
from pathlib import Path
from typing import Any, Dict, List, Optional

from .models import AudioOutputMode, ScaffoldStage, StepRecord, SvaraPack, WorkspaceMode

MIGRATIONS = [
    """
    CREATE TABLE IF NOT EXISTS sessions (session_id TEXT PRIMARY KEY, pack_json TEXT NOT NULL, mode TEXT NOT NULL, audio_mode TEXT NOT NULL,
        scaffold_stage INTEGER NOT NULL, teacher_confirmed_note TEXT);
    CREATE TABLE IF NOT EXISTS session_steps (session_id TEXT NOT NULL, step_index INTEGER NOT NULL, step_json TEXT NOT NULL, PRIMARY KEY (session_id, step_index),
        FOREIGN KEY (session_id) REFERENCES sessions(session_id) ON DELETE CASCADE);
    """,
    """
    ALTER TABLE sessions ADD COLUMN owner_hash TEXT;
    ALTER TABLE sessions ADD COLUMN status TEXT NOT NULL DEFAULT 'open';
    ALTER TABLE sessions ADD COLUMN created_at TEXT;
    ALTER TABLE sessions ADD COLUMN updated_at TEXT;
    CREATE INDEX idx_sessions_owner ON sessions(owner_hash, mode, status);
    CREATE TABLE packs (pack_id TEXT NOT NULL, owner_hash TEXT NOT NULL DEFAULT '', pack_json TEXT NOT NULL, tier TEXT, created_at TEXT NOT NULL, PRIMARY KEY (pack_id, owner_hash));
    CREATE TABLE audit_events (id INTEGER PRIMARY KEY AUTOINCREMENT, session_id TEXT NOT NULL, event TEXT NOT NULL, detail TEXT, at TEXT NOT NULL,
        FOREIGN KEY (session_id) REFERENCES sessions(session_id) ON DELETE CASCADE);
    """,
    """
    CREATE TABLE tasks (code TEXT PRIMARY KEY, teacher_hash TEXT NOT NULL, kind TEXT NOT NULL, title TEXT NOT NULL, body_json TEXT NOT NULL, created_at TEXT NOT NULL);
    CREATE INDEX idx_tasks_teacher ON tasks(teacher_hash);
    CREATE TABLE handins (id TEXT PRIMARY KEY, code TEXT NOT NULL REFERENCES tasks(code) ON DELETE CASCADE, student_hash TEXT NOT NULL, session_id TEXT NOT NULL, name TEXT NOT NULL,
        work_json TEXT NOT NULL, sent_at TEXT NOT NULL, UNIQUE (code, student_hash, session_id));
    CREATE INDEX idx_handins_student ON handins(student_hash);
    CREATE TABLE comments (handin_id TEXT NOT NULL REFERENCES handins(id) ON DELETE CASCADE, line INTEGER NOT NULL, text TEXT NOT NULL, at TEXT NOT NULL, PRIMARY KEY (handin_id, line));
    """,
]
_NOW = "strftime('%Y-%m-%dT%H:%M:%fZ','now')"


class SQLiteSessionStore:
    def __init__(self, db_path: str | Path = ":memory:") -> None:
        self.db_path = str(db_path)
        self._lock = threading.RLock()
        self._conn = sqlite3.connect(self.db_path, check_same_thread=False, timeout=10)
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._conn.execute("PRAGMA foreign_keys=ON")
        self._migrate()

    def _migrate(self) -> None:
        with self._lock:
            have = self._conn.execute("PRAGMA user_version").fetchone()[0]
            if have > len(MIGRATIONS):
                raise RuntimeError("This database was written by a newer version of SvaraGanit.")
            for i in range(have, len(MIGRATIONS)):
                self._conn.executescript(f"BEGIN; {MIGRATIONS[i]} PRAGMA user_version={i + 1}; COMMIT;")

    @property
    def schema_version(self) -> int:
        return self._conn.execute("PRAGMA user_version").fetchone()[0]

    def close(self) -> None:
        self._conn.close()

    def save_session(self, session_id: str, pack: SvaraPack, mode: WorkspaceMode, audio_mode: AudioOutputMode, scaffold_stage: ScaffoldStage, steps: List[StepRecord],
                     teacher_confirmed_note: Optional[str] = None, owner_hash: Optional[str] = None, status: str = "open") -> None:
        """Insert or update a session. Steps already stored are never rewritten; two writers racing for one index raise IntegrityError."""
        with self._lock, self._conn:
            self._conn.execute(
                f"""INSERT INTO sessions (session_id, pack_json, mode, audio_mode, scaffold_stage, teacher_confirmed_note, owner_hash, status, created_at, updated_at)
                VALUES (?,?,?,?,?,?,?,?,{_NOW},{_NOW}) ON CONFLICT(session_id) DO UPDATE SET pack_json=excluded.pack_json, audio_mode=excluded.audio_mode, scaffold_stage=excluded.scaffold_stage,
                teacher_confirmed_note=COALESCE(excluded.teacher_confirmed_note, sessions.teacher_confirmed_note), status=excluded.status, updated_at=excluded.updated_at""",
                (session_id, pack.model_dump_json(), mode.value, audio_mode.value, int(scaffold_stage), teacher_confirmed_note, owner_hash, status))
            have = self._conn.execute("SELECT COUNT(*) FROM session_steps WHERE session_id=?", (session_id,)).fetchone()[0]
            self._conn.executemany("INSERT INTO session_steps (session_id, step_index, step_json) VALUES (?,?,?)", [(session_id, s.step_index, s.model_dump_json()) for s in steps[have:]])

    def load_session_record(self, session_id: str) -> Optional[Dict[str, Any]]:
        with self._lock:
            row = self._conn.execute("SELECT pack_json, mode, audio_mode, scaffold_stage, teacher_confirmed_note, owner_hash, status, created_at FROM sessions WHERE session_id=?", (session_id,)).fetchone()
            if not row:
                return None
            steps = self._conn.execute("SELECT step_json FROM session_steps WHERE session_id=? ORDER BY step_index", (session_id,)).fetchall()
        return {"pack": SvaraPack.model_validate_json(row[0]), "mode": WorkspaceMode(row[1]), "audio_mode": AudioOutputMode(row[2]), "scaffold_stage": ScaffoldStage(row[3]), "teacher_confirmed_note": row[4],
                "owner_hash": row[5], "status": row[6], "created_at": row[7], "steps": [StepRecord.model_validate_json(s[0]) for s in steps]}

    def delete_session(self, session_id: str) -> None:
        with self._lock, self._conn:
            self._conn.execute("DELETE FROM sessions WHERE session_id=?", (session_id,))

    def list_sessions(self, owner_hash: str) -> List[Dict[str, Any]]:
        with self._lock:
            rows = self._conn.execute("SELECT session_id, mode, status, created_at, updated_at, json_extract(pack_json,'$.title') FROM sessions WHERE owner_hash=? ORDER BY updated_at DESC LIMIT 200", (owner_hash,)).fetchall()
        return [dict(zip(("session_id", "mode", "status", "created_at", "updated_at", "title"), r)) for r in rows]

    def has_open_assessment(self, owner_hash: str) -> bool:
        with self._lock:
            return bool(self._conn.execute("SELECT 1 FROM sessions WHERE owner_hash=? AND mode='exam_slate' AND status='open' LIMIT 1", (owner_hash,)).fetchone())

    def wipe_owner(self, owner_hash: str) -> int:
        """Erase everything stored for one owner. Used by "Wipe guest data"."""
        with self._lock:
            with self._conn:
                n = self._conn.execute("DELETE FROM sessions WHERE owner_hash=?", (owner_hash,)).rowcount
                self._conn.execute("DELETE FROM packs WHERE owner_hash=?", (owner_hash,))
                self._conn.execute("DELETE FROM handins WHERE student_hash=?", (owner_hash,))
                self._conn.execute("DELETE FROM tasks WHERE teacher_hash=?", (owner_hash,))
            self._conn.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        return n

    def save_pack(self, pack: SvaraPack, owner_hash: str = "") -> None:
        tier = (pack.scene or pack.data_table)
        with self._lock, self._conn:
            self._conn.execute(f"INSERT OR REPLACE INTO packs VALUES (?,?,?,?,{_NOW})", (pack.pack_id, owner_hash, pack.model_dump_json(), tier.verification_tier.value if tier else None))

    def load_pack(self, pack_id: str, owner_hash: str = "") -> Optional[SvaraPack]:
        with self._lock:
            row = self._conn.execute("SELECT pack_json FROM packs WHERE pack_id=? AND owner_hash=?", (pack_id, owner_hash)).fetchone()
        return SvaraPack.model_validate_json(row[0]) if row else None

    # ------------------------------------------------------------------ teacher and student
    def _rows(self, sql: str, args: tuple, names: str) -> List[Dict[str, Any]]:
        with self._lock:
            return [dict(zip(names.split(), r)) for r in self._conn.execute(sql, args).fetchall()]

    def save_task(self, code: str, teacher: str, kind: str, title: str, body_json: str) -> None:
        with self._lock, self._conn:
            self._conn.execute(f"INSERT INTO tasks VALUES (?,?,?,?,?,{_NOW})", (code, teacher, kind, title, body_json))

    def task(self, code: str) -> Optional[Dict[str, Any]]:
        r = self._rows("SELECT code, teacher_hash, kind, title, body_json, created_at FROM tasks WHERE code=?", (code,), "code teacher kind title body created_at")
        return r[0] if r else None

    def tasks_of(self, teacher: str) -> List[Dict[str, Any]]:
        return self._rows("SELECT code, kind, title, created_at, (SELECT COUNT(*) FROM handins h WHERE h.code=t.code) FROM tasks t WHERE teacher_hash=? ORDER BY created_at DESC", (teacher,), "code kind title created_at handins")

    def delete_task(self, code: str) -> None:
        with self._lock, self._conn:
            self._conn.execute("DELETE FROM tasks WHERE code=?", (code,))

    def save_handin(self, new_id: str, code: str, student: str, session_id: str, name: str, work_json: str) -> str:
        """Sending the same work again replaces the earlier copy and keeps the teacher's comments, whose line numbers never move."""
        with self._lock, self._conn:
            self._conn.execute(f"""INSERT INTO handins VALUES (?,?,?,?,?,?,{_NOW}) ON CONFLICT(code, student_hash, session_id) DO UPDATE SET name=excluded.name, work_json=excluded.work_json, sent_at=excluded.sent_at""",
                               (new_id, code, student, session_id, name, work_json))
            return self._conn.execute("SELECT sent_at FROM handins WHERE code=? AND student_hash=? AND session_id=?", (code, student, session_id)).fetchone()[0]

    def handin_of(self, code: str, student: str, session_id: str) -> Optional[str]:
        r = self._rows("SELECT work_json FROM handins WHERE code=? AND student_hash=? AND session_id=?", (code, student, session_id), "work")
        return r[0]["work"] if r else None

    def handin_teacher(self, handin_id: str) -> Optional[Dict[str, Any]]:
        r = self._rows("SELECT t.teacher_hash, h.work_json FROM handins h JOIN tasks t ON t.code=h.code WHERE h.id=?", (handin_id,), "teacher work")
        return r[0] if r else None

    def handins_for(self, code: str) -> List[Dict[str, Any]]:
        out = self._rows("SELECT id, name, work_json, sent_at FROM handins WHERE code=? ORDER BY sent_at DESC", (code,), "id name work sent_at")
        for h in out:
            h["comments"] = self._rows("SELECT line, text, at FROM comments WHERE handin_id=? ORDER BY line", (h["id"],), "line text at")
        return out

    def set_comment(self, handin_id: str, line: int, text: str) -> None:
        with self._lock, self._conn:
            self._conn.execute("DELETE FROM comments WHERE handin_id=? AND line=?", (handin_id, line))
            if text:
                self._conn.execute(f"INSERT INTO comments VALUES (?,?,?,{_NOW})", (handin_id, line, text))

    def comments_for(self, student: str) -> List[Dict[str, Any]]:
        return self._rows("SELECT h.session_id, c.line, c.text, c.at FROM comments c JOIN handins h ON h.id=c.handin_id WHERE h.student_hash=? ORDER BY c.line", (student,), "session_id line text at")

    def audit(self, session_id: str, event: str, detail: str = "") -> None:
        with self._lock, self._conn:
            self._conn.execute(f"INSERT INTO audit_events (session_id, event, detail, at) VALUES (?,?,?,{_NOW})", (session_id, event, detail[:500]))

    def audit_log(self, session_id: str) -> List[Dict[str, Any]]:
        with self._lock:
            rows = self._conn.execute("SELECT event, detail, at FROM audit_events WHERE session_id=? ORDER BY id", (session_id,)).fetchall()
        return [dict(zip(("event", "detail", "at"), r)) for r in rows]

    def confirm_tier2_scene(self, session_id: str, teacher_note: str) -> bool:
        """Record a human confirmation. The machine tier is left as it was, so a reader can tell the two apart."""
        rec = self.load_session_record(session_id)
        if not rec:
            return False
        for part in (rec["pack"].scene, rec["pack"].data_table):
            if part:
                part.human_confirmed = True
        self.save_session(session_id, rec["pack"], rec["mode"], rec["audio_mode"], rec["scaffold_stage"], rec["steps"], teacher_note, rec["owner_hash"], rec["status"])
        self.audit(session_id, "TEACHER_CONFIRMED", teacher_note)
        return True


__all__ = ["SQLiteSessionStore", "MIGRATIONS"]
