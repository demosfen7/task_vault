from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder


def status_keyboard(task_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="✅ Выполнено", callback_data=f"status:{task_id}:done")
    builder.button(text="⏳ В процессе", callback_data=f"status:{task_id}:in_progress")
    builder.button(text="⏸ Отложено", callback_data=f"status:{task_id}:postponed")
    builder.adjust(1)
    return builder.as_markup()
