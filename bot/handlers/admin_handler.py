"""Обработчики административных команд."""

from aiogram import Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from bot.config import Config
from bot.handlers.states import (
    AdminCompleteStates,
    AdminLoginStates,
    AdminUserAddStates,
    AdminUserDelStates,
    AdminUserEditStates,
)
from bot.keyboards.keyboards import AdminKeyboard, MainKeyboard
from bot.logic.admin_manager import AdminManager
from bot.logic.auth_manager import AuthManager
from bot.logic.task_manager import TaskManager
from bot.utils.password import read_password

router = Router()


def setup_admin_handlers(
    admin_manager: AdminManager,
    auth_manager: AuthManager,
    task_manager: TaskManager,
    config: Config,
) -> Router:
    """Регистрирует административные обработчики с зависимостями."""

    def _require_admin(message: Message) -> bool:
        """Проверяет права администратора и отправляет сообщение при отказе."""
        if not auth_manager.is_admin(message.from_user.id):
            return False
        return True

    @router.message(Command("admin_login"))
    async def cmd_admin_login(message: Message, state: FSMContext) -> None:
        """Запускает вход администратора по паролю из .env."""
        if auth_manager.is_admin(message.from_user.id):
            await message.answer(
                "✅ Вы уже вошли как администратор.",
                reply_markup=AdminKeyboard.build(),
            )
            return
        await state.set_state(AdminLoginStates.waiting_password)
        await message.answer("Введите пароль администратора:")

    @router.message(AdminLoginStates.waiting_password)
    async def process_admin_password(message: Message, state: FSMContext) -> None:
        """Проверяет пароль администратора и открывает админ-сессию."""
        password = await read_password(message)
        if auth_manager.verify_admin_password(password, config.admin_password):
            auth_manager.login_admin(message.from_user.id)
            await message.answer(
                "🔑 Вход администратора выполнен.",
                reply_markup=AdminKeyboard.build(),
            )
        else:
            await message.answer("❌ Неверный пароль администратора.")
        await state.clear()

    @router.message(Command("admin_logout"))
    async def cmd_admin_logout(message: Message) -> None:
        """Завершает административную сессию."""
        if auth_manager.is_admin(message.from_user.id):
            auth_manager.logout_admin(message.from_user.id)
            await message.answer(
                "👋 Административная сессия завершена.",
                reply_markup=MainKeyboard.build(),
            )
        else:
            await message.answer("ℹ️ Вы не были авторизованы как администратор.")

    @router.message(Command("admin_users"))
    async def cmd_admin_users(message: Message) -> None:
        """Показывает список всех пользователей."""
        if not _require_admin(message):
            await message.answer("🔒 Требуется вход администратора: /admin_login")
            return
        users = admin_manager.get_all_users()
        await message.answer(
            admin_manager.format_users_list(users),
            parse_mode="HTML",
        )

    @router.message(Command("admin_user_add"))
    async def cmd_admin_user_add(message: Message, state: FSMContext) -> None:
        """Запускает добавление нового пользователя."""
        if not _require_admin(message):
            await message.answer("🔒 Требуется вход администратора: /admin_login")
            return
        await state.set_state(AdminUserAddStates.waiting_username)
        await message.answer("Введите имя нового пользователя (без @):")

    @router.message(AdminUserAddStates.waiting_username)
    async def process_admin_add_username(message: Message, state: FSMContext) -> None:
        """Сохраняет имя и запрашивает пароль для нового пользователя."""
        username = message.text.strip().lstrip("@").lower()
        if admin_manager.user_exists(username):
            await message.answer(f"❌ Пользователь @{username} уже существует.")
            await state.clear()
            return
        await state.update_data(username=username)
        await state.set_state(AdminUserAddStates.waiting_password)
        await message.answer("Введите пароль для нового пользователя:")

    @router.message(AdminUserAddStates.waiting_password)
    async def process_admin_add_password(message: Message, state: FSMContext) -> None:
        """Создаёт пользователя в базе данных."""
        data = await state.get_data()
        username = data.get("username", "")
        password = await read_password(message)
        user = admin_manager.add_user(username, password)
        await message.answer(f"✅ Пользователь @{user.user} добавлен.")
        await state.clear()

    @router.message(Command("admin_user_del"))
    async def cmd_admin_user_del(message: Message, state: FSMContext) -> None:
        """Запускает удаление пользователя."""
        if not _require_admin(message):
            await message.answer("🔒 Требуется вход администратора: /admin_login")
            return
        await state.set_state(AdminUserDelStates.waiting_username)
        await message.answer("Введите имя пользователя для удаления (без @):")

    @router.message(AdminUserDelStates.waiting_username)
    async def process_admin_del_username(message: Message, state: FSMContext) -> None:
        """Удаляет пользователя из базы данных."""
        username = message.text.strip().lstrip("@").lower()
        if admin_manager.delete_user(username):
            await message.answer(f"✅ Пользователь @{username} удалён.")
        else:
            await message.answer(f"❌ Пользователь @{username} не найден.")
        await state.clear()

    @router.message(Command("admin_user_edit"))
    async def cmd_admin_user_edit(message: Message, state: FSMContext) -> None:
        """Запускает изменение пароля пользователя."""
        if not _require_admin(message):
            await message.answer("🔒 Требуется вход администратора: /admin_login")
            return
        await state.set_state(AdminUserEditStates.waiting_username)
        await message.answer("Введите имя пользователя для смены пароля (без @):")

    @router.message(AdminUserEditStates.waiting_username)
    async def process_admin_edit_username(message: Message, state: FSMContext) -> None:
        """Сохраняет имя и запрашивает новый пароль."""
        username = message.text.strip().lstrip("@").lower()
        if not admin_manager.user_exists(username):
            await message.answer(f"❌ Пользователь @{username} не найден.")
            await state.clear()
            return
        await state.update_data(username=username)
        await state.set_state(AdminUserEditStates.waiting_password)
        await message.answer("Введите новый пароль:")

    @router.message(AdminUserEditStates.waiting_password)
    async def process_admin_edit_password(message: Message, state: FSMContext) -> None:
        """Обновляет пароль пользователя в базе данных."""
        data = await state.get_data()
        username = data.get("username", "")
        new_password = await read_password(message)
        if admin_manager.edit_user_password(username, new_password):
            await message.answer(f"✅ Пароль пользователя @{username} обновлён.")
        else:
            await message.answer(f"❌ Не удалось обновить пароль.")
        await state.clear()

    @router.message(Command("admin_complete"))
    async def cmd_admin_complete(message: Message, state: FSMContext) -> None:
        """Запускает отметку задачи как выполненной."""
        if not _require_admin(message):
            await message.answer("🔒 Требуется вход администратора: /admin_login")
            return
        await state.set_state(AdminCompleteStates.waiting_task_id)
        await message.answer("Введите ID задачи для отметки «выполнена»:")

    @router.message(AdminCompleteStates.waiting_task_id)
    async def process_admin_complete_task_id(message: Message, state: FSMContext) -> None:
        """Помечает задачу выполненной по указанному ID."""
        try:
            task_id = int(message.text.strip())
        except ValueError:
            await message.answer("❌ Введите числовой ID задачи.")
            await state.clear()
            return

        if task_manager.complete_task(task_id):
            await message.answer(f"✅ Задача #{task_id} отмечена как выполненная.")
        else:
            await message.answer(f"❌ Задача #{task_id} не найдена.")
        await state.clear()

    return router
