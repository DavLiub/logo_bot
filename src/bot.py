from __future__ import annotations

import asyncio
import logging
from pathlib import Path

from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties
from aiogram.fsm.storage.memory import MemoryStorage

from src.config import load_config
from src.db import Database, NullDatabase
from src.handlers import booking, misc, screening, start, topics
from src.utils.fsm_storage import SQLiteFSMStorage


async def main() -> None:
    """Configure and run the Telegram bot."""
    logging.basicConfig(level=logging.INFO)
    config = load_config()

    if config.use_db:
        db_path = Path(config.db_path)
        db_path.parent.mkdir(parents=True, exist_ok=True)
        db = Database(str(db_path))
        db.init()
        storage = SQLiteFSMStorage(db)
    else:
        db = NullDatabase()
        logging.info("USE_DB=false: running without SQLite persistence.")
        storage = MemoryStorage()
    bot = Bot(
        token=config.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher(storage=storage)
    dp["db"] = db
    dp["config"] = config

    dp.include_router(start.router)
    dp.include_router(topics.router)
    dp.include_router(screening.router)
    dp.include_router(booking.router)
    dp.include_router(misc.router)

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
