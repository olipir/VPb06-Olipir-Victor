"""Менеджер подключения к SQLite и операции с таблицами."""

import hashlib
import os
import sqlite3
from datetime import datetime
from typing import List, Optional

from bot.models.enums import TaskStatus
from bot.models.task import Task
from bot.models.user import User


class DatabaseManager:
    """Класс для работы с базой данных SQLite."""

    def __init__(self, db_path: str) -> None:
        """Инициализирует путь к файлу базы данных."""
        self.db_path = db_path
        db_dir = os.path.dirname(db_path)
        if db_dir:
            os.makedirs(db_dir, exist_ok=True)
        self._init_tables()

    def _get_connection(self) -> sqlite3.Connection:
        """Создаёт и возвращает подключение к базе данных."""
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        return connection

    def _init_tables(self) -> None:
        """Создаёт таблицы tasks и users, если они ещё не существуют."""
        with self._get_connection() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    text TEXT NOT NULL,
                    user TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'в работе',
                    created_at TEXT NOT NULL,
                    deadline TEXT
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user TEXT UNIQUE NOT NULL,
                    psw TEXT NOT NULL
                )
                """
            )
            connection.commit()

    @staticmethod
    def _hash_password(password: str) -> str:
        """Возвращает SHA-256 хеш пароля для безопасного хранения."""
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    # --- Операции с задачами ---

    def add_task(
        self,
        text: str,
        username: str,
        deadline: Optional[datetime] = None,
    ) -> Task:
        """Добавляет новую задачу и возвращает созданную запись."""
        created_at = datetime.now()
        with self._get_connection() as connection:
            cursor = connection.execute(
                """
                INSERT INTO tasks (text, user, status, created_at, deadline)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    text,
                    username,
                    TaskStatus.IN_PROGRESS.value,
                    created_at.isoformat(),
                    deadline.isoformat() if deadline else None,
                ),
            )
            connection.commit()
            task_id = cursor.lastrowid

        return Task(
            id=task_id,
            text=text,
            user=username,
            status=TaskStatus.IN_PROGRESS,
            created_at=created_at,
            deadline=deadline,
        )

    def get_all_tasks(self) -> List[Task]:
        """Возвращает список всех задач из базы данных."""
        with self._get_connection() as connection:
            rows = connection.execute(
                "SELECT id, text, user, status, created_at, deadline FROM tasks ORDER BY id"
            ).fetchall()
        return [Task.from_row(tuple(row)) for row in rows]

    def get_task_by_id(self, task_id: int) -> Optional[Task]:
        """Возвращает задачу по идентификатору или None, если не найдена."""
        with self._get_connection() as connection:
            row = connection.execute(
                """
                SELECT id, text, user, status, created_at, deadline
                FROM tasks WHERE id = ?
                """,
                (task_id,),
            ).fetchone()
        return Task.from_row(tuple(row)) if row else None

    def update_task_status(self, task_id: int, status: TaskStatus) -> bool:
        """Обновляет статус задачи. Возвращает True при успешном обновлении."""
        with self._get_connection() as connection:
            cursor = connection.execute(
                "UPDATE tasks SET status = ? WHERE id = ?",
                (status.value, task_id),
            )
            connection.commit()
        return cursor.rowcount > 0

    def mark_overdue_tasks(self) -> int:
        """Помечает просроченные активные задачи и возвращает количество обновлённых."""
        now = datetime.now().isoformat()
        with self._get_connection() as connection:
            cursor = connection.execute(
                """
                UPDATE tasks
                SET status = ?
                WHERE status = ?
                  AND deadline IS NOT NULL
                  AND deadline < ?
                """,
                (TaskStatus.OVERDUE.value, TaskStatus.IN_PROGRESS.value, now),
            )
            connection.commit()
        return cursor.rowcount

    # --- Операции с пользователями ---

    def add_user(self, username: str, password: str) -> User:
        """Добавляет нового пользователя в таблицу users."""
        password_hash = self._hash_password(password)
        with self._get_connection() as connection:
            cursor = connection.execute(
                "INSERT INTO users (user, psw) VALUES (?, ?)",
                (username.lower(), password_hash),
            )
            connection.commit()
            user_id = cursor.lastrowid
        return User(id=user_id, user=username.lower(), psw=password_hash)

    def delete_user(self, username: str) -> bool:
        """Удаляет пользователя по имени. Возвращает True при успехе."""
        with self._get_connection() as connection:
            cursor = connection.execute(
                "DELETE FROM users WHERE user = ?",
                (username.lower(),),
            )
            connection.commit()
        return cursor.rowcount > 0

    def update_user_password(self, username: str, new_password: str) -> bool:
        """Обновляет пароль пользователя. Возвращает True при успехе."""
        password_hash = self._hash_password(new_password)
        with self._get_connection() as connection:
            cursor = connection.execute(
                "UPDATE users SET psw = ? WHERE user = ?",
                (password_hash, username.lower()),
            )
            connection.commit()
        return cursor.rowcount > 0

    def get_user(self, username: str) -> Optional[User]:
        """Возвращает пользователя по имени или None, если не найден."""
        with self._get_connection() as connection:
            row = connection.execute(
                "SELECT id, user, psw FROM users WHERE user = ?",
                (username.lower(),),
            ).fetchone()
        return User.from_row(tuple(row)) if row else None

    def verify_user_password(self, username: str, password: str) -> bool:
        """Проверяет соответствие пароля пользователя записи в базе."""
        user = self.get_user(username)
        if not user:
            return False
        return user.psw == self._hash_password(password)

    def get_all_users(self) -> List[User]:
        """Возвращает список всех зарегистрированных пользователей."""
        with self._get_connection() as connection:
            rows = connection.execute(
                "SELECT id, user, psw FROM users ORDER BY id"
            ).fetchall()
        return [User.from_row(tuple(row)) for row in rows]
