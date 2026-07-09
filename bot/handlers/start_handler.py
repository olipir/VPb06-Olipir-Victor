"""Обработчик команды /start."""

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from bot.keyboards.keyboards import MainKeyboard

router = Router()


@router.message(Command("start"))
async def cmd_start(message: Message) -> None:
    """Приветствует пользователя и показывает основную клавиатуру."""
    welcome_text = (
        "👋 Добро пожаловать в бот для хранения задач!\n\n"
        "Доступные команды:\n"
        "/start — приветствие\n"
        "/add — добавить задачу (требуется вход)\n"
        "/list — список всех задач\n"
        "/list_csv — выгрузка задач в CSV\n"
        "/login — войти в систему\n"
        "/logout — выйти из системы\n\n"
        "Для администратора: /admin_login"
    )
    await message.answer(
        welcome_text,
        reply_markup=MainKeyboard.build(),
    )
