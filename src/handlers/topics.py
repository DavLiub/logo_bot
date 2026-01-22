from aiogram import Router
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from src.db import Database
from src.keyboards import booking_cta_kb, concern_kb, topics_kb, when_started_kb, back_menu_kb
from src.states import OtherTopicStates, TopicStates
from src.texts import ru

router = Router()


@router.callback_query(lambda c: c.data == "menu:topics")
async def menu_topics(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await callback.message.answer(ru.TOPIC_PICK_PROMPT, reply_markup=topics_kb())
    await callback.answer()


@router.callback_query(lambda c: c.data and c.data.startswith("topic:"))
async def pick_topic(callback: CallbackQuery, state: FSMContext) -> None:
    idx = int(callback.data.split(":")[1])
    topic_title = ru.TOPICS[idx]
    await state.update_data(topic=topic_title)
    if topic_title == "Другое (описать)":
        await state.set_state(OtherTopicStates.description)
        await callback.message.answer(ru.OTHER_TOPIC_PROMPT, reply_markup=back_menu_kb())
    else:
        await state.set_state(TopicStates.age)
        await callback.message.answer(ru.ASK_AGE, reply_markup=back_menu_kb())
    await callback.answer()


@router.message(TopicStates.age)
async def topic_age(message: Message, state: FSMContext) -> None:
    try:
        age = int(message.text.strip())
    except (ValueError, AttributeError):
        await message.answer(ru.ERROR_AGE_NUMBER, reply_markup=back_menu_kb())
        return
    if age < 1 or age > 12:
        await message.answer(ru.ERROR_AGE_RANGE, reply_markup=back_menu_kb())
        return
    await state.update_data(age=age)
    await state.set_state(TopicStates.concern)
    await message.answer(ru.ASK_CONCERN, reply_markup=concern_kb())


@router.callback_query(lambda c: c.data and c.data.startswith("concern:"))
async def topic_concern(callback: CallbackQuery, state: FSMContext) -> None:
    idx = int(callback.data.split(":")[1])
    concern = ru.TOPIC_CONCERN_OPTIONS[idx]
    if concern == "Другое":
        await state.set_state(TopicStates.concern_other)
        await callback.message.answer(ru.ASK_CONCERN_OTHER, reply_markup=back_menu_kb())
        await callback.answer()
        return
    await state.update_data(concern=concern)
    await state.set_state(TopicStates.started)
    await callback.message.answer(ru.ASK_STARTED, reply_markup=when_started_kb())
    await callback.answer()


@router.message(TopicStates.concern_other)
async def topic_concern_other(message: Message, state: FSMContext) -> None:
    text = (message.text or "").strip()
    if not text:
        await message.answer(ru.ERROR_CONCERN_EMPTY, reply_markup=back_menu_kb())
        return
    if len(text) > 500:
        await message.answer(ru.ERROR_TEXT_LONG_500, reply_markup=back_menu_kb())
        return
    await state.update_data(concern=text)
    await state.set_state(TopicStates.started)
    await message.answer(ru.ASK_STARTED, reply_markup=when_started_kb())


@router.callback_query(lambda c: c.data and c.data.startswith("started:"))
async def topic_started(callback: CallbackQuery, state: FSMContext, db: Database) -> None:
    idx = int(callback.data.split(":")[1])
    started = ru.WHEN_STARTED_OPTIONS[idx]
    data = await state.update_data(started=started)
    db.log_event(callback.from_user.id, "topic_flow_completed", data)
    await state.clear()
    topic_title = data.get("topic", "")
    topic_idx = ru.TOPICS.index(topic_title) if topic_title in ru.TOPICS else None
    await callback.message.answer(ru.TOPIC_RESPONSE, reply_markup=booking_cta_kb(topic_idx=topic_idx))
    await callback.answer()


@router.message(OtherTopicStates.description)
async def other_topic(message: Message, state: FSMContext, db: Database) -> None:
    text = (message.text or "").strip()
    if not text:
        await message.answer(ru.ERROR_OTHER_EMPTY, reply_markup=back_menu_kb())
        return
    if len(text) > 1000:
        await message.answer(ru.ERROR_TEXT_LONG_1000, reply_markup=back_menu_kb())
        return
    data = await state.update_data(description=text)
    db.log_event(message.from_user.id, "topic_other", data)
    await state.clear()
    await message.answer(ru.OTHER_TOPIC_THANKS, reply_markup=booking_cta_kb(topic_idx=ru.TOPICS.index("Другое (описать)")))


@router.callback_query(StateFilter(TopicStates, OtherTopicStates), lambda c: c.data == "nav:back")
async def topics_back(callback: CallbackQuery, state: FSMContext) -> None:
    current = await state.get_state()
    if current in {TopicStates.age.state, OtherTopicStates.description.state}:
        await state.clear()
        await callback.message.answer(ru.TOPIC_PICK_PROMPT, reply_markup=topics_kb())
    elif current == TopicStates.concern.state:
        await state.set_state(TopicStates.age)
        await callback.message.answer(ru.ASK_AGE, reply_markup=back_menu_kb())
    elif current == TopicStates.concern_other.state:
        await state.set_state(TopicStates.concern)
        await callback.message.answer(ru.ASK_CONCERN, reply_markup=concern_kb())
    elif current == TopicStates.started.state:
        await state.set_state(TopicStates.concern)
        await callback.message.answer(ru.ASK_CONCERN, reply_markup=concern_kb())
    else:
        await callback.message.answer(ru.TOPIC_PICK_PROMPT, reply_markup=topics_kb())
    await callback.answer()
