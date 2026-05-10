from sqlalchemy.ext.asyncio import AsyncSession

from app.db import repository as repo


async def log(
    session: AsyncSession,
    task_id: int,
    user_id: int,
    action: str,
    old_value: str | None = None,
    new_value: str | None = None,
) -> None:
    await repo.add_history(
        session,
        task_id=task_id,
        user_id=user_id,
        action=action,
        old_value=old_value,
        new_value=new_value,
    )
