import logging

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from app.db.repository import get_done_tasks, get_or_create_user
from app.db.session import AsyncSessionLocal
from app.services import task_service
from app.states.task_states import TaskFlow
from app.utils.formatters import format_done_list

logger = logging.getLogger(__name__)
router = Router()


@router.message(Command("done"))
async def cmd_done(message: Message, state: FSMContext) -> None:
    async with AsyncSessionLocal() as session:
        user = await get_or_create_user(
            session,
            telegram_user_id=message.from_user.id,
            username=message.from_user.username,
            first_name=message.from_user.first_name,
        )
        tasks = await get_done_tasks(session, user.id)
        task_ids = [t.id for t in tasks]
        text = format_done_list(tasks)

    if not tasks:
        await message.answer(text)
        return

    await state.set_state(TaskFlow.waiting_for_done_task_selection)
    await state.update_data(done_task_ids=task_ids)
    await message.answer(text)


@router.message(TaskFlow.waiting_for_done_task_selection)
async def handle_done_task_number(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    task_ids: list[int] = data.get("done_task_ids", [])

    try:
        number = int(message.text.strip())
    except (ValueError, TypeError):
        await message.answer("Введи номер задачи для удаления.")
        return

    if number < 1 or number > len(task_ids):
        await message.answer(f"Нет задачи с номером {number}.")
        return

    task_id = task_ids[number - 1]

    async with AsyncSessionLocal() as session:
        user = await get_or_create_user(
            session,
            telegram_user_id=message.from_user.id,
            username=message.from_user.username,
            first_name=message.from_user.first_name,
        )
        deleted = await task_service.remove_task(session, task_id, user.id)

    await state.clear()
    if deleted:
        await message.answer("Задача удалена.")
    else:
        await message.answer("Не удалось удалить задачу.")
