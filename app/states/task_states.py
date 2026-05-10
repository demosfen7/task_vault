from aiogram.fsm.state import State, StatesGroup


class TaskFlow(StatesGroup):
    waiting_for_category_after_create = State()
    waiting_for_list_category = State()
    waiting_for_task_selection = State()
    waiting_for_reminder_interval = State()
    waiting_for_done_task_selection = State()
