import logging

from aiogram import F, Router
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from app.db.repository import get_active_tasks, get_or_create_user
from app.db.session import AsyncSessionLocal
from app.keyboards.categories import category_keyboard, list_category_keyboard
from app.keyboards.reminders import reminder_keyboard
from app.services import task_service
from app.states.task_states import TaskFlow
from app.utils.formatters import format_task_detail, format_task_list

logger = logging.getLogger(__name__)
router = Router()

MAX_TEXT_LEN = 500


# ── Добавление задачи ──────────────────────────────────────────────────────────

@router.message(StateFilter(None), F.text & ~F.text.startswith("/"))
async def handle_new_task(message: Message, state: FSMContext) -> None:
    text = message.text.strip()
    if not text:
        return
    if len(text) > MAX_TEXT_LEN:
        text = text[:MAX_TEXT_LEN]

    async with AsyncSessionLocal() as session:
        user = await get_or_create_user(
            session,
            telegram_user_id=message.from_user.id,
            username=message.from_user.username,
            first_name=message.from_user.first_name,
        )
        task = await task_service.add_task(session, user.id, text)
        task_id = task.id
        user_id = user.id

    await state.set_state(TaskFlow.waiting_for_category_after_create)
    await state.update_data(task_id=task_id, user_id=user_id)

    await message.answer(
        "Задача сохранена. К какой категории отнести?",
        reply_markup=category_keyboard(),
    )


@router.callback_query(TaskFlow.waiting_for_category_after_create, F.data.startswith("cat:"))
async def handle_category_choice(callback: CallbackQuery, state: FSMContext) -> None:
    data = await state.get_data()
    task_id: int = data["task_id"]
    user_id: int = data["user_id"]
    chosen = callback.data.split(":", 1)[1]

    category = "Другое" if chosen == "skip" else chosen

    async with AsyncSessionLocal() as session:
        await task_service.set_category(session, task_id, category, user_id)

    await state.clear()
    await callback.message.edit_text(f"Категория: {category}. Готово.")
    await callback.answer()


# ── /list ─────────────────────────────────────────────────────────────────────

@router.message(Command("list"))
async def cmd_list(message: Message, state: FSMContext) -> None:
    await state.set_state(TaskFlow.waiting_for_list_category)
    await message.answer("Что показать?", reply_markup=list_category_keyboard())


@router.callback_query(TaskFlow.waiting_for_list_category, F.data.startswith("listcat:"))
async def handle_list_category(callback: CallbackQuery, state: FSMContext) -> None:
    category = callback.data.split(":", 1)[1]

    async with AsyncSessionLocal() as session:
        user = await get_or_create_user(
            session,
            telegram_user_id=callback.from_user.id,
            username=callback.from_user.username,
            first_name=callback.from_user.first_name,
        )
        tasks = await get_active_tasks(session, user.id, category)
        task_ids = [t.id for t in tasks]
        text = format_task_list(tasks, category)

    if not tasks:
        await callback.message.edit_text(
            f"Задач в категории «{category}» нет."
        )
        await state.clear()
        await callback.answer()
        return

    await state.set_state(TaskFlow.waiting_for_task_selection)
    await state.update_data(task_ids=task_ids, category=category)

    await callback.message.edit_text(text)
    await callback.answer()


@router.message(TaskFlow.waiting_for_task_selection)
async def handle_task_number(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    task_ids: list[int] = data.get("task_ids", [])

    try:
        number = int(message.text.strip())
    except (ValueError, TypeError):
        await message.answer("Пожалуйста, введи номер задачи из списка.")
        return

    if number < 1 or number > len(task_ids):
        await message.answer(f"Нет задачи с номером {number}. Введи корректный номер.")
        return

    task_id = task_ids[number - 1]

    async with AsyncSessionLocal() as session:
        user = await get_or_create_user(
            session,
            telegram_user_id=message.from_user.id,
            username=message.from_user.username,
            first_name=message.from_user.first_name,
        )
        task = await task_service.select_task_for_work(session, task_id, user.id)

    if not task:
        await message.answer("Задача не найдена.")
        await state.clear()
        return

    await state.set_state(TaskFlow.waiting_for_reminder_interval)
    await state.update_data(selected_task_id=task_id, user_id=user.id)

    detail = format_task_detail(task)
    await message.answer(
        f"{detail}\n\nЧерез сколько напомнить о результате?",
        reply_markup=reminder_keyboard(),
    )


@router.callback_query(TaskFlow.waiting_for_reminder_interval, F.data.startswith("remind:"))
async def handle_reminder_choice(callback: CallbackQuery, state: FSMContext) -> None:
    data = await state.get_data()
    task_id: int = data["selected_task_id"]
    user_id: int = data["user_id"]
    interval = callback.data.split(":", 1)[1]

    if interval == "done":
        async with AsyncSessionLocal() as session:
            await task_service.resolve_task(session, task_id, user_id, "done")
        await state.clear()
        await callback.message.edit_text("Отлично! Задача отмечена как выполненная.")
        await callback.answer()
        return

    async with AsyncSessionLocal() as session:
        await task_service.schedule_followup(session, task_id, user_id, interval)

    await state.clear()

    if interval == "Без напоминания":
        await callback.message.edit_text("Задача отмечена как «в процессе».")
    else:
        await callback.message.edit_text(f"Напомню через {interval}. Удачи!")
    await callback.answer()


# ── Follow-up статус ──────────────────────────────────────────────────────────

@router.callback_query(F.data.startswith("status:"))
async def handle_status_update(callback: CallbackQuery) -> None:
    _, task_id_str, status = callback.data.split(":", 2)
    task_id = int(task_id_str)

    status_labels = {
        "done": "Выполнено",
        "in_progress": "В процессе",
        "postponed": "Отложено",
    }

    async with AsyncSessionLocal() as session:
        user = await get_or_create_user(
            session,
            telegram_user_id=callback.from_user.id,
            username=callback.from_user.username,
            first_name=callback.from_user.first_name,
        )
        await task_service.resolve_task(session, task_id, user.id, status)

    label = status_labels.get(status, status)
    await callback.message.edit_text(f"Отмечено: {label}.")
    await callback.answer()
