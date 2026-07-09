"""Модель пользователя для аутентификации."""

from dataclasses import dataclass


@dataclass
class User:
    """Сущность пользователя из таблицы users."""

    id: int
    user: str
    psw: str

    @classmethod
    def from_row(cls, row: tuple) -> "User":
        """Создаёт объект User из строки результата SQL-запроса."""
        return cls(id=row[0], user=row[1], psw=row[2])
