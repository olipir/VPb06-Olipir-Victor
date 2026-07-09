"""Клавиатуры бота для основного и административного меню."""

from aiogram.types import KeyboardButton, ReplyKeyboardMarkup


class MainKeyboard:
    """Класс основной клавиатуры для обычных пользователей."""

    @staticmethod
    def build() -> ReplyKeyboardMarkup:
        """Создаёт клавиатуру с основными командами бота."""
        buttons = [
            [KeyboardButton(text="/list"), KeyboardButton(text="/list_csv")],
            [KeyboardButton(text="/add"), KeyboardButton(text="/login")],
            [KeyboardButton(text="/logout"), KeyboardButton(text="/start")],
        ]
        return ReplyKeyboardMarkup(
            keyboard=buttons,
            resize_keyboard=True,
            input_field_placeholder="Выберите команду",
        )


class AdminKeyboard:
    """Класс клавиатуры для администратора."""

    @staticmethod
    def build() -> ReplyKeyboardMarkup:
        """Создаёт клавиатуру с административными командами."""
        buttons = [
            [KeyboardButton(text="/admin_users")],
            [KeyboardButton(text="/admin_user_add")],
            [KeyboardButton(text="/admin_user_del")],
            [KeyboardButton(text="/admin_user_edit")],
            [KeyboardButton(text="/admin_complete")],
            [KeyboardButton(text="/admin_logout")],
            [KeyboardButton(text="/start")],
        ]
        return ReplyKeyboardMarkup(
            keyboard=buttons,
            resize_keyboard=True,
            input_field_placeholder="Команды администратора",
        )
