import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import BotCommand

from app.config import settings
from app.db.session import init_db
from app.handlers import common, done, start, tasks
from app.services.reminder_service import reminder_loop, stop_reminder_loop

logger = logging.getLogger(__name__)

BOT_COMMANDS = [
    BotCommand(command="list",   description="📋 Мои задачи"),
    BotCommand(command="done",   description="✅ Выполненные задачи"),
    BotCommand(command="help",   description="❓ Справка"),
    BotCommand(command="cancel", description="✖️ Отменить действие"),
]


async def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    await init_db()

    bot = Bot(
        token=settings.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    await bot.set_my_commands(BOT_COMMANDS)
    logger.info("Bot commands menu set")

    dp = Dispatcher(storage=MemoryStorage())

    # Порядок важен: common (cancel) — первым, чтобы /cancel работал в любом состоянии
    dp.include_router(common.router)
    dp.include_router(start.router)
    dp.include_router(done.router)
    dp.include_router(tasks.router)

    reminder_task = asyncio.create_task(
        reminder_loop(bot, settings.reminder_interval_seconds)
    )

    logger.info("Bot started")
    try:
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        stop_reminder_loop()
        reminder_task.cancel()
        await bot.session.close()
        logger.info("Bot stopped")
