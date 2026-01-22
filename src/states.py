from aiogram.fsm.state import State, StatesGroup


class TopicStates(StatesGroup):
    age = State()
    concern = State()
    concern_other = State()
    started = State()


class OtherTopicStates(StatesGroup):
    description = State()


class ScreeningStates(StatesGroup):
    age = State()
    q1 = State()
    q2 = State()
    q3 = State()
    q4 = State()
    q5 = State()
    q6 = State()


class BookingStates(StatesGroup):
    name = State()
    phone = State()
    format = State()
    time = State()
