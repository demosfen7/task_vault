from datetime import datetime, timedelta
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.db import repository as repo
from app.db.models import Task
from app.utils.enums import ReminderInterval


def parse_followup_time(interval: str) -> Optional[datetime]:
    now = datetime.utcnow()

    if interval == ReminderInterval.MIN_15:
        return now + timedelta(minutes=15)
    if interval == ReminderInterval.MIN_30:
        return now + timedelta(minutes=30)
    if interval == ReminderInterval.HOUR_1:
        return now + timedelta(hours=1)
    if interval == ReminderInterval.HOUR_3:
        return now + timedelta(hours=3)
    if interval == ReminderInterval.TODAY:
        # Сегодня через 6 часов, но не позже 20:00 UTC
        candidate = now + timedelta(hours=6)
        eod = now.replace(hour=17, minute=0, second=0, microsecond=0)
        return min(candidate, eod) if candidate.date() == now.date() else eod
    if interval == ReminderInterval.TOMORROW:
        tomorrow = (now + timedelta(days=1)).replace(
            hour=7, minute=0, second=0, microsecond=0
        )
        return tomorrow
    # Без напоминания
    return None


async def add_task(session: AsyncSession, user_id: int, text: str) -> Task:
    return await repo.create_task(session, user_id, text)


async def set_category(
    session: AsyncSession, task_id: int, category: str, user_id: int
) -> Optional[Task]:
    task = await repo.set_task_category(session, task_id, category)
    if task:
        await repo.add_history(
            session, task_id, user_id,
            action="category_set",
            new_value=category,
        )
    return task


async def select_task_for_work(
    session: AsyncSession, task_id: int, user_id: int
) -> Optional[Task]:
    await repo.add_history(session, task_id, user_id, action="selected")
    return await repo.get_task(session, task_id, user_id)


async def schedule_followup(
    session: AsyncSession,
    task_id: int,
    user_id: int,
    interval: str,
) -> Optional[Task]:
    followup_at = parse_followup_time(interval)
    if followup_at is None:
        task = await repo.set_task_in_progress(session, task_id)
        await repo.add_history(session, task_id, user_id, action="status_in_progress")
        return task

    task = await repo.set_followup(session, task_id, followup_at)
    await repo.add_history(
        session, task_id, user_id,
        action="followup_set",
        new_value=followup_at.isoformat(),
    )
    return task


async def resolve_task(
    session: AsyncSession, task_id: int, user_id: int, status: str
) -> Optional[Task]:
    task = await repo.update_task_status(session, task_id, status)
    if task:
        await repo.add_history(
            session, task_id, user_id,
            action=f"status_{status}",
        )
    return task


async def remove_task(
    session: AsyncSession, task_id: int, user_id: int
) -> bool:
    await repo.add_history(session, task_id, user_id, action="deleted")
    return await repo.delete_task(session, task_id, user_id)
