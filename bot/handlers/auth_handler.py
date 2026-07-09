"""Обработчики аутентификации пользователей."""

from aiogram import Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from bot.database.db_manager import DatabaseManager
from bot.handlers.states import LoginStates
from bot.logic.auth_manager import AuthManager
from bot.utils.password import read_password

router = Router()


def setup_auth_handlers(
    auth_manager: AuthManager,
    database: DatabaseManager,
) -> Router:
    """Регистрирует обработчики аутентификации с зависимостями."""

    @router.message(Command("login"))
    async def cmd_login(message: Message, state: FSMContext) -> None:
        """Запускает диалог входа пользователя."""
        if auth_manager.is_user_authenticated(message.from_user.id):
            username = auth_manager.get_authenticated_username(message.from_user.id)
            await message.answer(f"✅ Вы уже вошли как @{username}.")
            return
        await state.set_state(LoginStates.waiting_username)
        await message.answer("Введите имя пользователя (без @):")

    @router.message(LoginStates.waiting_username)
    async def process_login_username(message: Message, state: FSMContext) -> None:
        """Сохраняет имя пользователя и запрашивает пароль."""
        username = message.text.strip().lstrip("@").lower()
        if not database.get_user(username):
            await message.answer(
                "❌ Пользователь не найден. Обратитесь к администратору."
            )
            await state.clear()
            return
        await state.update_data(username=username)
        await state.set_state(LoginStates.waiting_password)
        await message.answer("Введите пароль:")

    @router.message(LoginStates.waiting_password)
    async def process_login_password(message: Message, state: FSMContext) -> None:
        """Проверяет пароль и открывает сессию пользователя."""
        data = await state.get_data()
        username = data.get("username", "")
        password = await read_password(message)

        if database.verify_user_password(username, password):
            auth_manager.login_user(message.from_user.id, username)
            await message.answer(f"✅ Вход выполнен. Добро пожаловать, @{username}!")
        else:
            await message.answer("❌ Неверный пароль. Попробуйте снова: /login")

        await state.clear()

    @router.message(Command("logout"))
    async def cmd_logout(message: Message) -> None:
        """Завершает сессию аутентифицированного пользователя."""
        if auth_manager.is_user_authenticated(message.from_user.id):
            auth_manager.logout_user(message.from_user.id)
            await message.answer("👋 Вы вышли из системы.")
        else:
            await message.answer("ℹ️ Вы не были авторизованы.")

    return router
