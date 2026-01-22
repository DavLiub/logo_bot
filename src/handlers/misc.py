from aiogram import Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from src.keyboards import back_menu_kb, main_menu_kb
from src.texts import ru

router = Router()


@router.callback_query(lambda c: c.data == "nav:menu")
async def nav_menu(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await callback.message.answer(ru.WELCOME, reply_markup=main_menu_kb())
    await callback.answer()


@router.callback_query(lambda c: c.data == "menu:about")
async def menu_about(callback: CallbackQuery) -> None:
    await callback.message.answer(ru.ABOUT, reply_markup=main_menu_kb())
    await callback.answer()


@router.callback_query(lambda c: c.data == "menu:policy")
async def menu_policy(callback: CallbackQuery) -> None:
    await callback.message.answer(ru.DISCLAIMER, reply_markup=main_menu_kb())
    await callback.answer()


@router.message(Command("policy"))
@router.message(Command("disclaimer"))
async def cmd_policy(message: Message) -> None:
    await message.answer(ru.DISCLAIMER, reply_markup=main_menu_kb())


@router.message()
async def fallback_message(message: Message, state: FSMContext) -> None:
    if await state.get_state():
        await message.answer(ru.GENERIC_UNEXPECTED, reply_markup=back_menu_kb())
        return
    await message.answer(ru.GENERIC_UNEXPECTED, reply_markup=main_menu_kb())
