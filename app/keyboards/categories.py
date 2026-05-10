from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.utils.enums import ACTIVE_CATEGORIES, LIST_FILTER_CATEGORIES


def category_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура для выбора категории при создании задачи."""
    builder = InlineKeyboardBuilder()
    for cat in ACTIVE_CATEGORIES:
        builder.button(text=cat.value, callback_data=f"cat:{cat.value}")
    builder.button(text="Пропустить", callback_data="cat:skip")
    builder.adjust(3)
    return builder.as_markup()


def list_category_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура для выбора категории в /list."""
    builder = InlineKeyboardBuilder()
    for cat in LIST_FILTER_CATEGORIES:
        builder.button(text=cat.value, callback_data=f"listcat:{cat.value}")
    builder.adjust(3)
    return builder.as_markup()
