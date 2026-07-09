"""Бизнес-логика администрирования пользователей и задач."""

from typing import List, Optional

from bot.database.db_manager import DatabaseManager
from bot.models.user import User


class AdminManager:
    """Класс для административных операций над пользователями."""

    def __init__(self, database: DatabaseManager) -> None:
        """Принимает экземпляр менеджера базы данных."""
        self.database = database

    def add_user(self, username: str, password: str) -> User:
        """Добавляет нового пользователя, доступного для аутентификации."""
        return self.database.add_user(username=username, password=password)

    def delete_user(self, username: str) -> bool:
        """Удаляет пользователя из таблицы users."""
        return self.database.delete_user(username)

    def edit_user_password(self, username: str, new_password: str) -> bool:
        """Изменяет пароль существующего пользователя."""
        return self.database.update_user_password(username, new_password)

    def get_all_users(self) -> List[User]:
        """Возвращает список всех пользователей для отображения администратору."""
        return self.database.get_all_users()

    def format_users_list(self, users: List[User]) -> str:
        """Формирует текстовый список пользователей для чата."""
        if not users:
            return "👥 Пользователи не найдены."
        lines = ["👥 <b>Список пользователей:</b>\n"]
        for user in users:
            lines.append(f"#{user.id} — @{user.user}")
        return "\n".join(lines)

    def user_exists(self, username: str) -> bool:
        """Проверяет наличие пользователя в базе данных."""
        return self.database.get_user(username) is not None
