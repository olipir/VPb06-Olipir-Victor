"""Загрузка конфигурации бота из переменных окружения."""

import os
import urllib.request
from dataclasses import dataclass
from typing import Optional

from dotenv import load_dotenv

load_dotenv()


@dataclass
class Config:
    """Класс конфигурации приложения."""

    bot_token: str
    admin_password: str
    db_path: str = "data/tasks.db"
    proxy: Optional[str] = None


def _resolve_proxy() -> Optional[str]:
    """
    Определяет URL прокси для подключения к Telegram API.

    Сначала читает TELEGRAM_PROXY из .env, затем — системные настройки Windows.
    """
    env_proxy = os.getenv("TELEGRAM_PROXY", "").strip()
    if env_proxy:
        return env_proxy

    system_proxies = urllib.request.getproxies()
    return system_proxies.get("https") or system_proxies.get("http")


def load_config() -> Config:
    """Загружает и возвращает объект конфигурации из файла .env."""
    bot_token = os.getenv("BOT_TOKEN", "")
    admin_password = os.getenv("ADMIN_PASSWORD", "")

    if not bot_token:
        raise ValueError("BOT_TOKEN не задан в файле .env")
    if not admin_password:
        raise ValueError("ADMIN_PASSWORD не задан в файле .env")

    return Config(
        bot_token=bot_token,
        admin_password=admin_password,
        proxy=_resolve_proxy(),
    )
