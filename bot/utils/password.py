"""Утилиты для безопасного ввода пароля в Telegram."""

from aiogram.exceptions import TelegramBadRequest
from aiogram.types import Message


def mask_password(password: str) -> str:
    """Возвращает строку из символов * той же длины, что и пароль."""
    return "*" * len(password)


async def read_password(message: Message) -> str:
    """
    Читает пароль из сообщения пользователя.

    Удаляет исходное сообщение с паролем и отправляет в чат
    маскированную строку из символов * вместо введённых знаков.
    """
    password = (message.text or "").strip()
    masked = mask_password(password)

    try:
        await message.delete()
    except TelegramBadRequest:
        pass

    if masked:
        await message.answer(masked)

    return password
