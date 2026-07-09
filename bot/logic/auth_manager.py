"""Бизнес-логика аутентификации пользователей и администратора."""

from typing import Dict, Optional, Set


class AuthManager:
    """Управляет сессиями аутентифицированных пользователей и администратора."""

    def __init__(self) -> None:
        """Инициализирует хранилища активных сессий в памяти."""
        self._authenticated_users: Dict[int, str] = {}
        self._admin_sessions: Set[int] = set()

    def login_user(self, telegram_id: int, username: str) -> None:
        """Сохраняет сессию аутентифицированного пользователя."""
        self._authenticated_users[telegram_id] = username.lower()

    def logout_user(self, telegram_id: int) -> None:
        """Завершает сессию пользователя."""
        self._authenticated_users.pop(telegram_id, None)

    def is_user_authenticated(self, telegram_id: int) -> bool:
        """Проверяет, прошёл ли пользователь аутентификацию."""
        return telegram_id in self._authenticated_users

    def get_authenticated_username(self, telegram_id: int) -> Optional[str]:
        """Возвращает имя аутентифицированного пользователя или None."""
        return self._authenticated_users.get(telegram_id)

    def login_admin(self, telegram_id: int) -> None:
        """Открывает административную сессию для пользователя Telegram."""
        self._admin_sessions.add(telegram_id)

    def logout_admin(self, telegram_id: int) -> None:
        """Завершает административную сессию."""
        self._admin_sessions.discard(telegram_id)

    def is_admin(self, telegram_id: int) -> bool:
        """Проверяет, авторизован ли пользователь как администратор."""
        return telegram_id in self._admin_sessions

    def verify_admin_password(self, password: str, admin_password: str) -> bool:
        """Сравнивает введённый пароль с паролем администратора из .env."""
        return password == admin_password
