"""
Persistent local SQLite progress database for FluidLab Studio.
Saves XP, completed modules, study streaks, notes, bookmarks, MCQ results,
typed short-answer attempts, and optional online AI settings.
"""

from __future__ import annotations

import datetime as dt
import json
import sqlite3
from pathlib import Path
from typing import Any


def default_db_path() -> Path:
    base = Path.home() / ".fluidlab_studio"
    base.mkdir(parents=True, exist_ok=True)
    return base / "progress.db"


RANKS: list[tuple[int, str, str]] = [
    (0, "Apprentice Wrench", "🔧"),
    (100, "Pressure Pilot", "💨"),
    (250, "Valve Whisperer", "⚙️"),
    (450, "Circuit Builder", "🔌"),
    (700, "Cascade Captain", "🚀"),
    (1000, "Automation Wizard", "🏆"),
]


def rank_for_xp(xp: int) -> tuple[str, str, int, int]:
    """Return (rank_name, emoji, current_floor, next_target)."""
    idx = 0
    for i, (threshold, _, _) in enumerate(RANKS):
        if xp >= threshold:
            idx = i
    _, name, emoji = RANKS[idx]
    floor = RANKS[idx][0]
    nxt = RANKS[idx + 1][0] if idx + 1 < len(RANKS) else floor + 250
    return name, emoji, floor, nxt


class ProgressStore:
    def __init__(self, db_path: Path | str | None = None) -> None:
        self.path = Path(db_path) if db_path else default_db_path()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(str(self.path))
        self.conn.row_factory = sqlite3.Row
        self._init_schema()
        self._touch_streak()

    def _init_schema(self) -> None:
        self.conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS module_progress (
                module_id TEXT PRIMARY KEY,
                completed INTEGER NOT NULL DEFAULT 0,
                bookmarked INTEGER NOT NULL DEFAULT 0,
                notes TEXT NOT NULL DEFAULT '',
                updated_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS mcq_attempts (
                mcq_id TEXT PRIMARY KEY,
                level INTEGER NOT NULL,
                correct INTEGER NOT NULL,
                selected_index INTEGER NOT NULL,
                attempted_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS typed_attempts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question_id TEXT NOT NULL,
                user_answer TEXT NOT NULL,
                score_pct INTEGER NOT NULL,
                mode TEXT NOT NULL,
                feedback TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS xp_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                reason TEXT NOT NULL,
                points INTEGER NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS custom_questions (
                id TEXT PRIMARY KEY,
                topic TEXT NOT NULL,
                question TEXT NOT NULL,
                model_answer TEXT NOT NULL,
                keywords_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            """
        )
        self.conn.commit()

    def _now(self) -> str:
        return dt.datetime.now(dt.timezone.utc).isoformat()

    def _touch_streak(self) -> None:
        today = dt.date.today().isoformat()
        last = self.get_setting("last_study_day", "")
        streak = int(self.get_setting("streak_days", "0") or 0)
        if last == today:
            return
        yesterday = (dt.date.today() - dt.timedelta(days=1)).isoformat()
        if last == yesterday:
            streak += 1
        else:
            streak = 1
        self.set_setting("last_study_day", today)
        self.set_setting("streak_days", str(streak))

    def get_setting(self, key: str, default: str = "") -> str:
        row = self.conn.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
        return str(row["value"]) if row else default

    def set_setting(self, key: str, value: str) -> None:
        self.conn.execute(
            "INSERT INTO settings (key, value) VALUES (?, ?) "
            "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (key, value),
        )
        self.conn.commit()

    def get_xp(self) -> int:
        row = self.conn.execute("SELECT COALESCE(SUM(points), 0) AS total FROM xp_log").fetchone()
        return int(row["total"]) if row else 0

    def add_xp(self, reason: str, points: int) -> int:
        self.conn.execute(
            "INSERT INTO xp_log (reason, points, created_at) VALUES (?, ?, ?)",
            (reason, points, self._now()),
        )
        self.conn.commit()
        return self.get_xp()

    def get_streak(self) -> int:
        return int(self.get_setting("streak_days", "1") or 1)

    def get_module(self, module_id: str) -> dict[str, Any]:
        row = self.conn.execute(
            "SELECT completed, bookmarked, notes FROM module_progress WHERE module_id = ?",
            (module_id,),
        ).fetchone()
        if not row:
            return {"completed": False, "bookmarked": False, "notes": ""}
        return {
            "completed": bool(row["completed"]),
            "bookmarked": bool(row["bookmarked"]),
            "notes": str(row["notes"]),
        }

    def save_module(
        self,
        module_id: str,
        *,
        completed: bool | None = None,
        bookmarked: bool | None = None,
        notes: str | None = None,
    ) -> bool:
        """Save module state. Returns True if newly marked completed (+XP awarded)."""
        cur = self.get_module(module_id)
        was_done = cur["completed"]
        new_done = cur["completed"] if completed is None else completed
        new_bm = cur["bookmarked"] if bookmarked is None else bookmarked
        new_notes = cur["notes"] if notes is None else notes
        self.conn.execute(
            """
            INSERT INTO module_progress (module_id, completed, bookmarked, notes, updated_at)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(module_id) DO UPDATE SET
                completed = excluded.completed,
                bookmarked = excluded.bookmarked,
                notes = excluded.notes,
                updated_at = excluded.updated_at
            """,
            (module_id, int(new_done), int(new_bm), new_notes, self._now()),
        )
        self.conn.commit()
        if new_done and not was_done:
            self.add_xp(f"Completed {module_id}", 25)
            return True
        return False

    def completed_count(self) -> int:
        row = self.conn.execute("SELECT COUNT(*) AS c FROM module_progress WHERE completed = 1").fetchone()
        return int(row["c"]) if row else 0

    def bookmark_count(self) -> int:
        row = self.conn.execute("SELECT COUNT(*) AS c FROM module_progress WHERE bookmarked = 1").fetchone()
        return int(row["c"]) if row else 0

    def record_mcq(self, mcq_id: str, level: int, correct: bool, selected_index: int) -> None:
        prev = self.conn.execute("SELECT correct FROM mcq_attempts WHERE mcq_id = ?", (mcq_id,)).fetchone()
        self.conn.execute(
            """
            INSERT INTO mcq_attempts (mcq_id, level, correct, selected_index, attempted_at)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(mcq_id) DO UPDATE SET
                correct = excluded.correct,
                selected_index = excluded.selected_index,
                attempted_at = excluded.attempted_at
            """,
            (mcq_id, level, int(correct), selected_index, self._now()),
        )
        self.conn.commit()
        if correct and (prev is None or not bool(prev["correct"])):
            self.add_xp(f"Solved MCQ {mcq_id}", 15)

    def mcq_stats(self) -> tuple[int, int]:
        row = self.conn.execute(
            "SELECT COUNT(*) AS total, COALESCE(SUM(correct), 0) AS right_c FROM mcq_attempts"
        ).fetchone()
        return int(row["right_c"]), int(row["total"])

    def get_mcq_map(self) -> dict[str, dict[str, Any]]:
        rows = self.conn.execute("SELECT mcq_id, correct, selected_index FROM mcq_attempts").fetchall()
        return {
            r["mcq_id"]: {"correct": bool(r["correct"]), "selected_index": int(r["selected_index"])}
            for r in rows
        }

    def record_typed_attempt(
        self, question_id: str, user_answer: str, score_pct: int, mode: str, feedback: str
    ) -> None:
        self.conn.execute(
            """
            INSERT INTO typed_attempts (question_id, user_answer, score_pct, mode, feedback, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (question_id, user_answer, score_pct, mode, feedback, self._now()),
        )
        self.conn.commit()
        if score_pct >= 60:
            self.add_xp(f"Typed answer {question_id}", 20)

    def typed_attempts_count(self) -> int:
        row = self.conn.execute("SELECT COUNT(*) AS c FROM typed_attempts").fetchone()
        return int(row["c"]) if row else 0

    def save_custom_question(
        self, qid: str, topic: str, question: str, model_answer: str, keywords: list[str]
    ) -> None:
        self.conn.execute(
            """
            INSERT OR REPLACE INTO custom_questions (id, topic, question, model_answer, keywords_json, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (qid, topic, question, model_answer, json.dumps(keywords), self._now()),
        )
        self.conn.commit()

    def list_custom_questions(self) -> list[dict[str, Any]]:
        rows = self.conn.execute(
            "SELECT id, topic, question, model_answer, keywords_json FROM custom_questions ORDER BY created_at DESC"
        ).fetchall()
        return [
            {
                "id": r["id"],
                "topic": r["topic"],
                "question": r["question"],
                "model_answer": r["model_answer"],
                "keywords": json.loads(r["keywords_json"]),
            }
            for r in rows
        ]

    def export_progress(self) -> dict[str, Any]:
        mods = [dict(r) for r in self.conn.execute("SELECT * FROM module_progress").fetchall()]
        mcqs = [dict(r) for r in self.conn.execute("SELECT * FROM mcq_attempts").fetchall()]
        typed = [dict(r) for r in self.conn.execute("SELECT * FROM typed_attempts").fetchall()]
        return {
            "xp": self.get_xp(),
            "streak_days": self.get_streak(),
            "modules": mods,
            "mcqs": mcqs,
            "typed_attempts": typed,
        }

    def reset_progress(self) -> None:
        self.conn.executescript(
            """
            DELETE FROM module_progress;
            DELETE FROM mcq_attempts;
            DELETE FROM typed_attempts;
            DELETE FROM xp_log;
            """
        )
        self.conn.commit()
