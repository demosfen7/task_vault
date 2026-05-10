from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.utils.enums import ReminderInterval


def reminder_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for interval in ReminderInterval:
        builder.button(text=interval.value, callback_data=f"remind:{interval.value}")
    builder.button(text="✅ Выполнено", callback_data="remind:done")
    builder.adjust(3)
    return builder.as_markup()
