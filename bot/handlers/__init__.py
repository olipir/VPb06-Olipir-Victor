"""Регистрация всех роутеров обработчиков команд."""

from aiogram import Router

from bot.config import Config
from bot.database.db_manager import DatabaseManager
from bot.handlers.admin_handler import setup_admin_handlers
from bot.handlers.auth_handler import setup_auth_handlers
from bot.handlers.start_handler import router as start_router
from bot.handlers.task_handler import setup_task_handlers
from bot.logic.admin_manager import AdminManager
from bot.logic.auth_manager import AuthManager
from bot.logic.task_manager import TaskManager


def create_main_router(
    config: Config,
    database: DatabaseManager,
    auth_manager: AuthManager,
    task_manager: TaskManager,
    admin_manager: AdminManager,
) -> Router:
    """Создаёт главный роутер и подключает все обработчики."""
    main_router = Router()
    main_router.include_router(start_router)
    main_router.include_router(
        setup_auth_handlers(auth_manager, database)
    )
    main_router.include_router(
        setup_task_handlers(task_manager, auth_manager)
    )
    main_router.include_router(
        setup_admin_handlers(admin_manager, auth_manager, task_manager, config)
    )
    return main_router
