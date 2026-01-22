from aiogram import Router
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from src.db import Database
from src.keyboards import back_menu_kb, booking_cta_kb, main_menu_kb, yes_no_kb
from src.states import ScreeningStates
from src.texts import ru

router = Router()

SCREENING_STATES = [
    ScreeningStates.q1,
    ScreeningStates.q2,
    ScreeningStates.q3,
    ScreeningStates.q4,
    ScreeningStates.q5,
    ScreeningStates.q6,
]


@router.callback_query(lambda c: c.data == "menu:screening")
async def menu_screening(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await state.set_state(ScreeningStates.age)
    await callback.message.answer(ru.SCREENING_INTRO, reply_markup=back_menu_kb())
    await callback.answer()


@router.message(ScreeningStates.age)
async def screening_age(message: Message, state: FSMContext) -> None:
    try:
        age = int(message.text.strip())
    except (ValueError, AttributeError):
        await message.answer(ru.ERROR_AGE_NUMBER, reply_markup=back_menu_kb())
        return
    if age < 1 or age > 12:
        await message.answer(ru.ERROR_AGE_RANGE, reply_markup=back_menu_kb())
        return
    await state.update_data(age=age, screening_score=0)
    await state.set_state(ScreeningStates.q1)
    await message.answer(ru.SCREENING_QUESTIONS[0], reply_markup=yes_no_kb())


@router.callback_query(lambda c: c.data and c.data.startswith("screening:"))
async def screening_answer(callback: CallbackQuery, state: FSMContext, db: Database) -> None:
    current = await state.get_state()
    if current not in {s.state for s in SCREENING_STATES}:
        await callback.message.answer(ru.GENERIC_UNEXPECTED, reply_markup=main_menu_kb())
        await callback.answer()
        return

    data = await state.get_data()
    score = int(data.get("screening_score", 0))
    if callback.data.endswith("yes"):
        score += 1
    await state.update_data(screening_score=score)

    idx = [s.state for s in SCREENING_STATES].index(current)
    if idx < len(SCREENING_STATES) - 1:
        next_state = SCREENING_STATES[idx + 1]
        await state.set_state(next_state)
        await callback.message.answer(ru.SCREENING_QUESTIONS[idx + 1], reply_markup=yes_no_kb())
        await callback.answer()
        return

    result_text = ru.SCREENING_RESULT_GREEN
    if score >= 4:
        result_text = ru.SCREENING_RESULT_RED
    elif score >= 2:
        result_text = ru.SCREENING_RESULT_YELLOW

    payload = await state.get_data()
    db.log_event(callback.from_user.id, "screening_completed", payload)
    await state.clear()
    await callback.message.answer(result_text, reply_markup=booking_cta_kb())
    await callback.answer()


@router.message(ScreeningStates.q1)
@router.message(ScreeningStates.q2)
@router.message(ScreeningStates.q3)
@router.message(ScreeningStates.q4)
@router.message(ScreeningStates.q5)
@router.message(ScreeningStates.q6)
async def screening_text_fallback(message: Message) -> None:
    await message.answer(ru.GENERIC_UNEXPECTED, reply_markup=yes_no_kb())


@router.callback_query(StateFilter(ScreeningStates), lambda c: c.data == "nav:back")
async def screening_back(callback: CallbackQuery, state: FSMContext) -> None:
    current = await state.get_state()
    if current == ScreeningStates.age.state:
        await state.clear()
        await callback.message.answer(ru.WELCOME, reply_markup=main_menu_kb())
        await callback.answer()
        return
    if current in {s.state for s in SCREENING_STATES}:
        idx = [s.state for s in SCREENING_STATES].index(current)
        if idx == 0:
            await state.set_state(ScreeningStates.age)
            await callback.message.answer(ru.SCREENING_INTRO, reply_markup=back_menu_kb())
        else:
            prev_state = SCREENING_STATES[idx - 1]
            await state.set_state(prev_state)
            await callback.message.answer(ru.SCREENING_QUESTIONS[idx - 1], reply_markup=yes_no_kb())
        await callback.answer()
        return
    await callback.answer()
