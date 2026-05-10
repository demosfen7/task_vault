from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from app.db.repository import get_or_create_user
from app.db.session import AsyncSessionLocal
from app.keyboards.main_menu import main_menu_keyboard

router = Router()

START_TEXT = (
    "Привет! Я <b>Хранитель задач</b> — спокойный помощник для хранения мыслей и дел.\n\n"
    "Просто отправь мне текст задачи — и я её сохраню.\n"
    "Кнопки внизу помогут посмотреть список и выполненные задачи."
)

HELP_TEXT = (
    "<b>Как пользоваться:</b>\n\n"
    "• Отправь любой текст — создастся задача.\n"
    "• <b>📋 Мои задачи</b> — выбери категорию, затем задачу, установи напоминание.\n"
    "• В назначенное время я спрошу, как дела с задачей.\n"
    "• <b>✅ Выполненные</b> — список выполненных, можно удалить.\n"
    "• /cancel — выйти из текущего сценария.\n\n"
    "<b>Категории:</b> Дом, Купить, Работа, Личное, Другое.\n"
    "<b>Интервалы напоминания:</b> 15 мин, 30 мин, 1 час, 3 часа, Сегодня, Завтра."
)


@router.message(Command("start"))
async def cmd_start(message: Message) -> None:
    async with AsyncSessionLocal() as session:
        await get_or_create_user(
            session,
            telegram_user_id=message.from_user.id,
            username=message.from_user.username,
            first_name=message.from_user.first_name,
        )
    await message.answer(START_TEXT, parse_mode="HTML", reply_markup=main_menu_keyboard())


@router.message(Command("help"))
async def cmd_help(message: Message) -> None:
    await message.answer(HELP_TEXT, parse_mode="HTML", reply_markup=main_menu_keyboard())


# ── Обработчики кнопок главного меню ─────────────────────────────────────────

@router.message(F.text == "📋 Мои задачи")
async def btn_list(message: Message, state: FSMContext) -> None:
    from app.handlers.tasks import cmd_list
    await cmd_list(message, state)


@router.message(F.text == "✅ Выполненные")
async def btn_done(message: Message, state: FSMContext) -> None:
    from app.handlers.done import cmd_done
    await cmd_done(message, state)


@router.message(F.text == "❓ Помощь")
async def btn_help(message: Message) -> None:
    await message.answer(HELP_TEXT, parse_mode="HTML", reply_markup=main_menu_keyboard())
