from aiogram import Router
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from src.config import Config
from src.db import Database
from src.keyboards import booking_format_kb, booking_time_kb, main_menu_kb, back_menu_kb
from src.states import BookingStates
from src.texts import ru

router = Router()


@router.callback_query(lambda c: c.data and c.data.startswith("menu:booking"))
async def menu_booking(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    if ":" in callback.data:
        parts = callback.data.split(":")
        if len(parts) == 3 and parts[2].isdigit():
            topic_idx = int(parts[2])
            if 0 <= topic_idx < len(ru.TOPICS):
                await state.update_data(topic=ru.TOPICS[topic_idx])
    await state.set_state(BookingStates.name)
    await callback.message.answer(ru.BOOKING_INTRO, reply_markup=back_menu_kb())
    await callback.answer()


@router.message(BookingStates.name)
async def booking_name(message: Message, state: FSMContext) -> None:
    name = (message.text or "").strip()
    if not name:
        await message.answer(ru.ERROR_NAME_EMPTY, reply_markup=back_menu_kb())
        return
    if len(name) > 100:
        await message.answer(ru.ERROR_NAME_LONG, reply_markup=back_menu_kb())
        return
    await state.update_data(name=name)
    await state.set_state(BookingStates.phone)
    await message.answer(ru.BOOKING_PHONE, reply_markup=back_menu_kb())


@router.message(BookingStates.phone)
async def booking_phone(message: Message, state: FSMContext) -> None:
    phone = (message.text or "").strip()
    if not phone:
        await message.answer(ru.ERROR_PHONE_EMPTY, reply_markup=back_menu_kb())
        return
    await state.update_data(phone=phone)
    await state.set_state(BookingStates.format)
    await message.answer(ru.BOOKING_FORMAT, reply_markup=booking_format_kb())


@router.callback_query(lambda c: c.data and c.data.startswith("format:"))
async def booking_format(callback: CallbackQuery, state: FSMContext) -> None:
    format_pref = callback.data.split(":", 1)[1]
    await state.update_data(format=format_pref)
    await state.set_state(BookingStates.time)
    await callback.message.answer(ru.BOOKING_TIME, reply_markup=booking_time_kb())
    await callback.answer()


@router.callback_query(lambda c: c.data and c.data.startswith("time:"))
async def booking_time(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    config: Config,
) -> None:
    time_pref = callback.data.split(":", 1)[1]
    data = await state.update_data(time_pref=time_pref)
    topic = data.get("topic") or ru.TOPIC_NOT_SET
    lead_id = db.add_lead(
        telegram_id=callback.from_user.id,
        name=data.get("name", ""),
        phone=data.get("phone", ""),
        format_pref=data.get("format", ""),
        time_pref=time_pref,
        topic=topic,
    )
    db.log_event(callback.from_user.id, "lead_created", {"lead_id": lead_id, "topic": topic})

    admin_text = ru.ADMIN_NEW_LEAD_TEMPLATE.format(
        name=data.get("name"),
        phone=data.get("phone"),
        format=data.get("format"),
        time=time_pref,
        topic=topic,
        telegram_id=callback.from_user.id,
    )
    await callback.bot.send_message(config.admin_chat_id, admin_text)
    await state.clear()
    await callback.message.answer(ru.BOOKING_DONE, reply_markup=main_menu_kb())
    await callback.answer()


@router.message(BookingStates.format)
@router.message(BookingStates.time)
async def booking_text_fallback(message: Message, state: FSMContext) -> None:
    current = await state.get_state()
    if current == BookingStates.format.state:
        await message.answer(ru.GENERIC_UNEXPECTED, reply_markup=booking_format_kb())
    else:
        await message.answer(ru.GENERIC_UNEXPECTED, reply_markup=booking_time_kb())


@router.callback_query(StateFilter(BookingStates), lambda c: c.data == "nav:back")
async def booking_back(callback: CallbackQuery, state: FSMContext) -> None:
    current = await state.get_state()
    if current == BookingStates.name.state:
        await state.clear()
        await callback.message.answer(ru.WELCOME, reply_markup=main_menu_kb())
    elif current == BookingStates.phone.state:
        await state.set_state(BookingStates.name)
        await callback.message.answer(ru.BOOKING_INTRO, reply_markup=back_menu_kb())
    elif current == BookingStates.format.state:
        await state.set_state(BookingStates.phone)
        await callback.message.answer(ru.BOOKING_PHONE, reply_markup=back_menu_kb())
    elif current == BookingStates.time.state:
        await state.set_state(BookingStates.format)
        await callback.message.answer(ru.BOOKING_FORMAT, reply_markup=booking_format_kb())
    await callback.answer()
