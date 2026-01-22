from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(frozen=True)
class Config:
    bot_token: str
    admin_chat_id: int
    db_path: str
    use_db: bool


def load_config() -> Config:
    """Load config from environment variables."""
    load_dotenv()
    bot_token = os.getenv("BOT_TOKEN", "").strip()
    admin_chat_id_raw = os.getenv("ADMIN_CHAT_ID", "").strip()
    db_path = os.getenv("DB_PATH", "./data/bot.db").strip()
    use_db_raw = os.getenv("USE_DB", "true").strip().lower()

    if not bot_token:
        raise ValueError("BOT_TOKEN is not set")
    if not admin_chat_id_raw:
        raise ValueError("ADMIN_CHAT_ID is not set")

    return Config(
        bot_token=bot_token,
        admin_chat_id=int(admin_chat_id_raw),
        db_path=db_path,
        use_db=use_db_raw not in {"0", "false", "no", "off"},
    )
