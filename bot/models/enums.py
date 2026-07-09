"""Перечисления статусов задач."""

from enum import Enum


class TaskStatus(str, Enum):
    """Допустимые статусы задачи в базе данных."""

    IN_PROGRESS = "в работе"
    COMPLETED = "выполнена"
    OVERDUE = "просрочена"
