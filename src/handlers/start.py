from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from src.db import Database
from src.keyboards import main_menu_kb
from src.texts import ru

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext, db: Database) -> None:
    await state.clear()
    db.add_user(message.from_user.id, message.from_user.first_name, message.from_user.username)
    db.log_event(message.from_user.id, "start", {"username": message.from_user.username})
    await message.answer(ru.WELCOME, reply_markup=main_menu_kb())
