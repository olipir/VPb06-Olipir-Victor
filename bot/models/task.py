"""Модель задачи."""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from bot.models.enums import TaskStatus


@dataclass
class Task:
    """Сущность задачи из таблицы tasks."""

    id: int
    text: str
    user: str
    status: TaskStatus
    created_at: datetime
    deadline: Optional[datetime]

    @classmethod
    def from_row(cls, row: tuple) -> "Task":
        """Создаёт объект Task из строки результата SQL-запроса."""
        return cls(
            id=row[0],
            text=row[1],
            user=row[2],
            status=TaskStatus(row[3]),
            created_at=datetime.fromisoformat(row[4]),
            deadline=datetime.fromisoformat(row[5]) if row[5] else None,
        )
