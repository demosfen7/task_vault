from datetime import datetime
from typing import Optional

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Task, TaskHistory, User


# ── Users ─────────────────────────────────────────────────────────────────────

async def get_or_create_user(
    session: AsyncSession,
    telegram_user_id: int,
    username: Optional[str] = None,
    first_name: Optional[str] = None,
) -> User:
    result = await session.execute(
        select(User).where(User.telegram_user_id == telegram_user_id)
    )
    user = result.scalar_one_or_none()
    if user is None:
        now = datetime.utcnow()
        user = User(
            telegram_user_id=telegram_user_id,
            username=username,
            first_name=first_name,
            created_at=now,
            updated_at=now,
        )
        session.add(user)
        await session.flush()
    else:
        user.username = username
        user.first_name = first_name
        user.updated_at = datetime.utcnow()
    await session.commit()
    await session.refresh(user)
    return user


# ── Tasks ─────────────────────────────────────────────────────────────────────

async def create_task(session: AsyncSession, user_id: int, text: str) -> Task:
    now = datetime.utcnow()
    task = Task(
        user_id=user_id,
        text=text,
        category="Другое",
        status="active",
        created_at=now,
        updated_at=now,
    )
    session.add(task)
    await session.commit()
    await session.refresh(task)
    return task


async def get_task(session: AsyncSession, task_id: int, user_id: int) -> Optional[Task]:
    result = await session.execute(
        select(Task).where(Task.id == task_id, Task.user_id == user_id)
    )
    return result.scalar_one_or_none()


async def get_active_tasks(
    session: AsyncSession,
    user_id: int,
    category: Optional[str] = None,
) -> list[Task]:
    stmt = select(Task).where(
        Task.user_id == user_id,
        Task.status.in_(["active", "in_progress", "postponed"]),
    )
    if category and category != "Все":
        stmt = stmt.where(Task.category == category)
    stmt = stmt.order_by(Task.created_at.asc())
    result = await session.execute(stmt)
    return list(result.scalars().all())


async def get_done_tasks(session: AsyncSession, user_id: int) -> list[Task]:
    result = await session.execute(
        select(Task)
        .where(Task.user_id == user_id, Task.status == "done")
        .order_by(Task.completed_at.desc())
    )
    return list(result.scalars().all())


async def set_task_category(
    session: AsyncSession, task_id: int, category: str
) -> Optional[Task]:
    result = await session.execute(select(Task).where(Task.id == task_id))
    task = result.scalar_one_or_none()
    if task:
        task.category = category
        task.updated_at = datetime.utcnow()
        await session.commit()
        await session.refresh(task)
    return task


async def set_followup(
    session: AsyncSession, task_id: int, followup_at: datetime
) -> Optional[Task]:
    result = await session.execute(select(Task).where(Task.id == task_id))
    task = result.scalar_one_or_none()
    if task:
        task.followup_at = followup_at
        task.status = "in_progress"
        task.updated_at = datetime.utcnow()
        await session.commit()
        await session.refresh(task)
    return task


async def set_task_in_progress(session: AsyncSession, task_id: int) -> Optional[Task]:
    result = await session.execute(select(Task).where(Task.id == task_id))
    task = result.scalar_one_or_none()
    if task:
        task.status = "in_progress"
        task.followup_at = None
        task.updated_at = datetime.utcnow()
        await session.commit()
        await session.refresh(task)
    return task


async def update_task_status(
    session: AsyncSession, task_id: int, status: str
) -> Optional[Task]:
    result = await session.execute(select(Task).where(Task.id == task_id))
    task = result.scalar_one_or_none()
    if task:
        now = datetime.utcnow()
        task.status = status
        task.followup_at = None
        task.updated_at = now
        if status == "done":
            task.completed_at = now
        await session.commit()
        await session.refresh(task)
    return task


async def mark_followup_sent(session: AsyncSession, task_id: int) -> None:
    result = await session.execute(select(Task).where(Task.id == task_id))
    task = result.scalar_one_or_none()
    if task:
        task.last_prompt_at = datetime.utcnow()
        task.followup_at = None
        await session.commit()


async def delete_task(session: AsyncSession, task_id: int, user_id: int) -> bool:
    result = await session.execute(
        select(Task).where(Task.id == task_id, Task.user_id == user_id)
    )
    task = result.scalar_one_or_none()
    if task:
        await session.delete(task)
        await session.commit()
        return True
    return False


async def get_pending_followups(session: AsyncSession) -> list[Task]:
    now = datetime.utcnow()
    result = await session.execute(
        select(Task).where(
            Task.followup_at != None,
            Task.followup_at <= now,
        )
    )
    return list(result.scalars().all())


# ── History ───────────────────────────────────────────────────────────────────

async def add_history(
    session: AsyncSession,
    task_id: int,
    user_id: int,
    action: str,
    old_value: Optional[str] = None,
    new_value: Optional[str] = None,
) -> TaskHistory:
    entry = TaskHistory(
        task_id=task_id,
        user_id=user_id,
        action=action,
        old_value=old_value,
        new_value=new_value,
        created_at=datetime.utcnow(),
    )
    session.add(entry)
    await session.commit()
    return entry
