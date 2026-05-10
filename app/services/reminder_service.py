import asyncio
import logging

from aiogram import Bot
from sqlalchemy import select

from app.db import repository as repo
from app.db.models import User
from app.db.session import AsyncSessionLocal
from app.keyboards.statuses import status_keyboard
from app.utils.formatters import format_followup

logger = logging.getLogger(__name__)

_running = False


async def check_and_send_followups(bot: Bot) -> None:
    async with AsyncSessionLocal() as session:
        tasks = await repo.get_pending_followups(session)
        for task in tasks:
            try:
                result = await session.execute(
                    select(User).where(User.id == task.user_id)
                )
                user = result.scalar_one_or_none()
                if not user:
                    continue

                text = format_followup(task)
                await bot.send_message(
                    chat_id=user.telegram_user_id,
                    text=text,
                    reply_markup=status_keyboard(task.id),
                )
                await repo.mark_followup_sent(session, task.id)
            except Exception as exc:
                logger.warning("Failed to send followup for task %s: %s", task.id, exc)


async def reminder_loop(bot: Bot, interval_seconds: int = 30) -> None:
    global _running
    _running = True
    logger.info("Reminder loop started (interval=%ds)", interval_seconds)
    while _running:
        try:
            await check_and_send_followups(bot)
        except Exception as exc:
            logger.error("Reminder loop error: %s", exc)
        await asyncio.sleep(interval_seconds)


def stop_reminder_loop() -> None:
    global _running
    _running = False
