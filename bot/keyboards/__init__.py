"""Пакет клавиатур Telegram-бота."""

from bot.keyboards.keyboards import AdminKeyboard, MainKeyboard
from bot.keyboards.calendar import CalendarKeyboard, TimeKeyboard

__all__ = ["MainKeyboard", "AdminKeyboard", "CalendarKeyboard", "TimeKeyboard"]
