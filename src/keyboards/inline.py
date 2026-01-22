from aiogram.utils.keyboard import InlineKeyboardBuilder

from src.texts import ru


def main_menu_kb():
    builder = InlineKeyboardBuilder()
    builder.button(text="Выбрать тему", callback_data="menu:topics")
    builder.button(text="Мини-скрининг: нужен ли логопед?", callback_data="menu:screening")
    builder.button(text="Записаться на консультацию", callback_data="menu:booking")
    builder.button(text="Обо мне", callback_data="menu:about")
    builder.button(text="Политика / Дисклеймер", callback_data="menu:policy")
    builder.adjust(1)
    return builder.as_markup()


def back_menu_kb():
    builder = InlineKeyboardBuilder()
    builder.button(text="Назад", callback_data="nav:back")
    builder.button(text="Главное меню", callback_data="nav:menu")
    builder.adjust(2)
    return builder.as_markup()


def topics_kb():
    builder = InlineKeyboardBuilder()
    for idx, title in enumerate(ru.TOPICS):
        builder.button(text=title, callback_data=f"topic:{idx}")
    builder.button(text="Главное меню", callback_data="nav:menu")
    builder.adjust(1)
    return builder.as_markup()


def concern_kb():
    builder = InlineKeyboardBuilder()
    for idx, title in enumerate(ru.TOPIC_CONCERN_OPTIONS):
        builder.button(text=title, callback_data=f"concern:{idx}")
    builder.button(text="Назад", callback_data="nav:back")
    builder.button(text="Главное меню", callback_data="nav:menu")
    builder.adjust(1)
    return builder.as_markup()


def when_started_kb():
    builder = InlineKeyboardBuilder()
    for idx, title in enumerate(ru.WHEN_STARTED_OPTIONS):
        builder.button(text=title, callback_data=f"started:{idx}")
    builder.button(text="Назад", callback_data="nav:back")
    builder.button(text="Главное меню", callback_data="nav:menu")
    builder.adjust(1)
    return builder.as_markup()


def yes_no_kb():
    builder = InlineKeyboardBuilder()
    builder.button(text="Да", callback_data="screening:yes")
    builder.button(text="Нет", callback_data="screening:no")
    builder.button(text="Назад", callback_data="nav:back")
    builder.button(text="Главное меню", callback_data="nav:menu")
    builder.adjust(2)
    return builder.as_markup()


def booking_format_kb():
    builder = InlineKeyboardBuilder()
    builder.button(text="Онлайн", callback_data="format:online")
    builder.button(text="Очно", callback_data="format:offline")
    builder.button(text="Назад", callback_data="nav:back")
    builder.button(text="Главное меню", callback_data="nav:menu")
    builder.adjust(2)
    return builder.as_markup()


def booking_time_kb():
    builder = InlineKeyboardBuilder()
    builder.button(text="Утро (будни)", callback_data="time:morning")
    builder.button(text="День (будни)", callback_data="time:day")
    builder.button(text="Вечер (будни)", callback_data="time:evening")
    builder.button(text="Выходные", callback_data="time:weekend")
    builder.button(text="Назад", callback_data="nav:back")
    builder.button(text="Главное меню", callback_data="nav:menu")
    builder.adjust(1)
    return builder.as_markup()


def booking_cta_kb(topic_idx: int | None = None):
    builder = InlineKeyboardBuilder()
    callback = "menu:booking"
    if topic_idx is not None:
        callback = f"menu:booking:{topic_idx}"
    builder.button(text="Записаться на консультацию", callback_data=callback)
    builder.button(text="Главное меню", callback_data="nav:menu")
    builder.adjust(1)
    return builder.as_markup()
