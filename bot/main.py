"""Точка входа Telegram-бота для хранения задач."""

import asyncio
import logging
import sys

from aiogram import Bot, Dispatcher
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.fsm.storage.memory import MemoryStorage

from bot.config import load_config
from bot.database.db_manager import DatabaseManager
from bot.handlers import create_main_router
from bot.logic.admin_manager import AdminManager
from bot.logic.auth_manager import AuthManager
from bot.logic.task_manager import TaskManager


def _create_bot_session(proxy: str | None) -> AiohttpSession:
    """Создаёт HTTP-сессию aiogram с прокси, если он настроен."""
    if proxy:
        logging.info("Используется прокси: %s", proxy)
        return AiohttpSession(proxy=proxy)
    return AiohttpSession()


async def main() -> None:
    """Запускает бота: инициализация зависимостей и polling."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )

    config = load_config()
    database = DatabaseManager(config.db_path)
    auth_manager = AuthManager()
    task_manager = TaskManager(database)
    admin_manager = AdminManager(database)

    session = _create_bot_session(config.proxy)
    bot = Bot(token=config.bot_token, session=session)
    dispatcher = Dispatcher(storage=MemoryStorage())

    main_router = create_main_router(
        config=config,
        database=database,
        auth_manager=auth_manager,
        task_manager=task_manager,
        admin_manager=admin_manager,
    )
    dispatcher.include_router(main_router)

    logging.info("Бот запущен")
    try:
        await dispatcher.start_polling(bot)
    except Exception as error:
        if "api.telegram.org" in str(error).lower():
            logging.error(
                "Не удалось подключиться к Telegram API. "
                "Проверьте интернет/VPN и укажите TELEGRAM_PROXY в .env "
                "(например: http://127.0.0.1:9934)."
            )
        raise
    finally:
        await bot.session.close()


if __name__ == "__main__":
    # На Windows уменьшает сетевые ошибки asyncio при работе с aiohttp.
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(main())
