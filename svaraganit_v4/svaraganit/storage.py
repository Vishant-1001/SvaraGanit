"""Crash-safe SQLite3 WAL persistence for SvaraGanit v5.0 sessions, mode-salted step ledgers, and Tier-2 teacher reviews."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Dict, List, Optional

from .models import AudioOutputMode, ScaffoldStage, StepRecord, SvaraPack, VerificationTier, WorkspaceMode


class SQLiteSessionStore:
    """Zero-daemon local SQLite persistence store (file-backed or `:memory:`) fixing FGA-07 RAM-only session loss."""

    def __init__(self, db_path: str | Path = ":memory:") -> None:
        self.db_path = str(db_path)
        self._conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self._conn.execute("PRAGMA journal_mode=WAL;")
        self._conn.execute("PRAGMA foreign_keys=ON;")
        self._init_schema()

    def _init_schema(self) -> None:
        self._conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS sessions (
                session_id TEXT PRIMARY KEY,
                pack_json TEXT NOT NULL,
                mode TEXT NOT NULL,
                audio_mode TEXT NOT NULL,
                scaffold_stage INTEGER NOT NULL,
                teacher_confirmed_note TEXT
            );
            CREATE TABLE IF NOT EXISTS session_steps (
                session_id TEXT NOT NULL,
                step_index INTEGER NOT NULL,
                step_json TEXT NOT NULL,
                PRIMARY KEY (session_id, step_index),
                FOREIGN KEY (session_id) REFERENCES sessions(session_id) ON DELETE CASCADE
            );
            """
        )
        self._conn.commit()

    def save_session(
        self,
        session_id: str,
        pack: SvaraPack,
        mode: WorkspaceMode,
        audio_mode: AudioOutputMode,
        scaffold_stage: ScaffoldStage,
        steps: List[StepRecord],
        teacher_confirmed_note: Optional[str] = None,
    ) -> None:
        with self._conn:
            self._conn.execute(
                """
                INSERT INTO sessions (session_id, pack_json, mode, audio_mode, scaffold_stage, teacher_confirmed_note)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(session_id) DO UPDATE SET
                    pack_json=excluded.pack_json,
                    mode=excluded.mode,
                    audio_mode=excluded.audio_mode,
                    scaffold_stage=excluded.scaffold_stage,
                    teacher_confirmed_note=COALESCE(excluded.teacher_confirmed_note, sessions.teacher_confirmed_note)
                """,
                (
                    session_id,
                    pack.model_dump_json(),
                    mode.value,
                    audio_mode.value,
                    int(scaffold_stage.value),
                    teacher_confirmed_note,
                ),
            )
            self._conn.execute("DELETE FROM session_steps WHERE session_id = ?", (session_id,))
            for step in steps:
                self._conn.execute(
                    "INSERT INTO session_steps (session_id, step_index, step_json) VALUES (?, ?, ?)",
                    (session_id, step.step_index, step.model_dump_json()),
                )

    def load_session_record(self, session_id: str) -> Optional[Dict[str, object]]:
        cur = self._conn.execute(
            "SELECT pack_json, mode, audio_mode, scaffold_stage, teacher_confirmed_note FROM sessions WHERE session_id = ?",
            (session_id,),
        )
        row = cur.fetchone()
        if not row:
            return None
        step_rows = self._conn.execute(
            "SELECT step_json FROM session_steps WHERE session_id = ? ORDER BY step_index ASC",
            (session_id,),
        ).fetchall()
        return {
            "pack": SvaraPack.model_validate(json.loads(row[0])),
            "mode": WorkspaceMode(row[1]),
            "audio_mode": AudioOutputMode(row[2]),
            "scaffold_stage": ScaffoldStage(int(row[3])),
            "teacher_confirmed_note": row[4],
            "steps": [StepRecord.model_validate(json.loads(sr[0])) for sr in step_rows],
        }

    def confirm_tier2_scene(self, session_id: str, teacher_note: str) -> bool:
        rec = self.load_session_record(session_id)
        if not rec:
            return False
        pack: SvaraPack = rec["pack"]  # type: ignore[assignment]
        if pack.scene:
            pack.scene.verification_tier = VerificationTier.TIER_1_VERIFIED
            pack.scene.discordance_reasons = []
        if pack.data_table:
            pack.data_table.verification_tier = VerificationTier.TIER_1_VERIFIED
        self.save_session(
            session_id=session_id,
            pack=pack,
            mode=rec["mode"],  # type: ignore[arg-type]
            audio_mode=rec["audio_mode"],  # type: ignore[arg-type]
            scaffold_stage=rec["scaffold_stage"],  # type: ignore[arg-type]
            steps=rec["steps"],  # type: ignore[arg-type]
            teacher_confirmed_note=teacher_note,
        )
        return True
