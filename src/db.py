from __future__ import annotations

import json
import sqlite3
import threading
from typing import Any, Dict, Optional


class Database:
    """Simple SQLite access layer with thread-safe operations."""

    def __init__(self, path: str) -> None:
        self._path = path
        self._lock = threading.Lock()
        self._conn = sqlite3.connect(self._path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row

    def init(self) -> None:
        """Create required tables if they don't exist."""
        with self._lock:
            cur = self._conn.cursor()
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    telegram_id INTEGER PRIMARY KEY,
                    first_name TEXT,
                    username TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS leads (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    telegram_id INTEGER,
                    name TEXT,
                    phone TEXT,
                    format TEXT,
                    time_pref TEXT,
                    topic TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    telegram_id INTEGER,
                    event TEXT,
                    payload_json TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS fsm_state (
                    key TEXT PRIMARY KEY,
                    state TEXT,
                    data_json TEXT,
                    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            self._conn.commit()

    def add_user(self, telegram_id: int, first_name: str, username: Optional[str]) -> None:
        """Insert a user if not already present."""
        with self._lock:
            self._conn.execute(
                """
                INSERT OR IGNORE INTO users (telegram_id, first_name, username)
                VALUES (?, ?, ?)
                """,
                (telegram_id, first_name, username),
            )
            self._conn.commit()

    def add_lead(
        self,
        telegram_id: int,
        name: str,
        phone: str,
        format_pref: str,
        time_pref: str,
        topic: str,
    ) -> int:
        """Insert a lead and return its ID."""
        with self._lock:
            cur = self._conn.execute(
                """
                INSERT INTO leads (telegram_id, name, phone, format, time_pref, topic)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (telegram_id, name, phone, format_pref, time_pref, topic),
            )
            self._conn.commit()
            return int(cur.lastrowid)

    def log_event(self, telegram_id: int, event: str, payload: Dict[str, Any]) -> None:
        """Persist a structured event for analytics/audit."""
        with self._lock:
            self._conn.execute(
                """
                INSERT INTO logs (telegram_id, event, payload_json)
                VALUES (?, ?, ?)
                """,
                (telegram_id, event, json.dumps(payload, ensure_ascii=False)),
            )
            self._conn.commit()

    def set_fsm(self, key: str, state: Optional[str], data: Dict[str, Any]) -> None:
        """Upsert FSM state and data by key."""
        payload = json.dumps(data, ensure_ascii=False)
        with self._lock:
            self._conn.execute(
                """
                INSERT INTO fsm_state (key, state, data_json, updated_at)
                VALUES (?, ?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(key) DO UPDATE SET
                    state=excluded.state,
                    data_json=excluded.data_json,
                    updated_at=CURRENT_TIMESTAMP
                """,
                (key, state, payload),
            )
            self._conn.commit()

    def get_fsm(self, key: str) -> tuple[Optional[str], Dict[str, Any]]:
        """Fetch FSM state and data by key."""
        with self._lock:
            cur = self._conn.execute(
                "SELECT state, data_json FROM fsm_state WHERE key = ?",
                (key,),
            )
            row = cur.fetchone()
        if not row:
            return None, {}
        state = row["state"]
        data_json = row["data_json"] or "{}"
        return state, json.loads(data_json)

    def delete_fsm(self, key: str) -> None:
        """Remove FSM state by key."""
        with self._lock:
            self._conn.execute("DELETE FROM fsm_state WHERE key = ?", (key,))
            self._conn.commit()


class NullDatabase:
    """No-op database for debugging without persistence."""

    def init(self) -> None:
        return None

    def add_user(self, telegram_id: int, first_name: str, username: Optional[str]) -> None:
        _ = telegram_id, first_name, username

    def add_lead(
        self,
        telegram_id: int,
        name: str,
        phone: str,
        format_pref: str,
        time_pref: str,
        topic: str,
    ) -> int:
        _ = telegram_id, name, phone, format_pref, time_pref, topic
        return 0

    def log_event(self, telegram_id: int, event: str, payload: Dict[str, Any]) -> None:
        _ = telegram_id, event, payload

    def set_fsm(self, key: str, state: Optional[str], data: Dict[str, Any]) -> None:
        _ = key, state, data

    def get_fsm(self, key: str) -> tuple[Optional[str], Dict[str, Any]]:
        _ = key
        return None, {}

    def delete_fsm(self, key: str) -> None:
        _ = key
