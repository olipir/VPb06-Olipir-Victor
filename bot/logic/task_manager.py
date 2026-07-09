"""Бизнес-логика работы с задачами."""

import csv
import io
from datetime import datetime
from html import escape
from typing import List, Optional

from bot.database.db_manager import DatabaseManager
from bot.models.enums import TaskStatus
from bot.models.task import Task


class TaskManager:
    """Класс для операций с задачами и их форматирования."""

    def __init__(self, database: DatabaseManager) -> None:
        """Принимает экземпляр менеджера базы данных."""
        self.database = database

    def add_task(
        self,
        text: str,
        username: str,
        deadline: Optional[datetime] = None,
    ) -> Task:
        """Добавляет новую задачу от имени указанного пользователя."""
        return self.database.add_task(text=text, username=username, deadline=deadline)

    def get_all_tasks(self) -> List[Task]:
        """Возвращает все задачи с актуализированными статусами просрочки."""
        self.database.mark_overdue_tasks()
        return self.database.get_all_tasks()

    def complete_task(self, task_id: int) -> bool:
        """Помечает задачу как выполненную администратором."""
        return self.database.update_task_status(task_id, TaskStatus.COMPLETED)

    def format_task_html(self, task: Task) -> str:
        """
        Форматирует задачу в HTML с цветовой индикацией по статусу.

        Telegram не поддерживает произвольные цвета текста,
        поэтому используются цветные маркеры и стили:
        зелёный — активна, серый — выполнена, красный — просрочена.
        """
        safe_text = escape(task.text)
        deadline_text = (
            f" (до {task.deadline.strftime('%d.%m.%Y %H:%M')})"
            if task.deadline
            else ""
        )
        meta = (
            f"\n   👤 {escape(task.user)} | "
            f"📅 {task.created_at.strftime('%d.%m.%Y %H:%M')}"
            f"{deadline_text}"
        )

        if task.status == TaskStatus.COMPLETED:
            return f"⚪ <s>{safe_text}</s>{meta}"
        if task.status == TaskStatus.OVERDUE:
            return f"🔴 <b>{safe_text}</b>{meta}"
        return f"🟢 {safe_text}{meta}"

    def format_tasks_list_html(self, tasks: List[Task]) -> str:
        """Формирует HTML-список всех задач для отправки в чат."""
        if not tasks:
            return "📭 Список задач пуст."

        lines = ["📋 <b>Список задач:</b>\n"]
        for task in tasks:
            lines.append(f"#{task.id} {self.format_task_html(task)}\n")
        return "\n".join(lines)

    def generate_csv(self, tasks: List[Task]) -> str:
        """Генерирует CSV-строку со всеми задачами."""
        output = io.StringIO()
        writer = csv.writer(output, delimiter=";", lineterminator="\n")
        writer.writerow(
            ["id", "text", "user", "status", "created_at", "deadline"]
        )
        for task in tasks:
            writer.writerow(
                [
                    task.id,
                    task.text,
                    task.user,
                    task.status.value,
                    task.created_at.isoformat(),
                    task.deadline.isoformat() if task.deadline else "",
                ]
            )
        return output.getvalue()

    @staticmethod
    def parse_deadline(deadline_str: str) -> Optional[datetime]:
        """
        Парсит срок выполнения из строки.

        Поддерживаемые форматы: ДД.ММ.ГГГГ ЧЧ:ММ или ДД.ММ.ГГГГ.
        Возвращает None при ошибке разбора.
        """
        formats = ["%d.%m.%Y %H:%M", "%d.%m.%Y"]
        for date_format in formats:
            try:
                return datetime.strptime(deadline_str.strip(), date_format)
            except ValueError:
                continue
        return None
