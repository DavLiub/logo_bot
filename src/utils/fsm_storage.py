from __future__ import annotations

from typing import Any, Dict, Optional

from aiogram.fsm.storage.base import BaseStorage, StorageKey

from src.db import Database


class SQLiteFSMStorage(BaseStorage):
    """SQLite-backed FSM storage to survive restarts."""

    def __init__(self, db: Database) -> None:
        self._db = db

    @staticmethod
    def _make_key(key: StorageKey) -> str:
        parts = [
            str(key.bot_id),
            str(key.chat_id),
            str(key.user_id),
            str(key.thread_id or 0),
            str(key.business_connection_id or 0),
            str(key.destiny or "default"),
        ]
        return ":".join(parts)

    async def set_state(self, key: StorageKey, state: Optional[str] = None) -> None:
        current_state, data = self._db.get_fsm(self._make_key(key))
        _ = current_state
        self._db.set_fsm(self._make_key(key), state, data)

    async def get_state(self, key: StorageKey) -> Optional[str]:
        state, _ = self._db.get_fsm(self._make_key(key))
        return state

    async def set_data(self, key: StorageKey, data: Dict[str, Any]) -> None:
        state, _ = self._db.get_fsm(self._make_key(key))
        self._db.set_fsm(self._make_key(key), state, data)

    async def get_data(self, key: StorageKey) -> Dict[str, Any]:
        _, data = self._db.get_fsm(self._make_key(key))
        return data

    async def update_data(self, key: StorageKey, data: Dict[str, Any]) -> Dict[str, Any]:
        current = await self.get_data(key)
        current.update(data)
        await self.set_data(key, current)
        return current

    async def close(self) -> None:
        return None

    async def wait_closed(self) -> None:
        return None
