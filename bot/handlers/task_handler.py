"""Обработчики команд работы с задачами."""

import os
import tempfile
from datetime import datetime

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, FSInputFile, Message

from bot.handlers.states import AddTaskStates
from bot.keyboards.calendar import CalendarKeyboard, TimeKeyboard
from bot.logic.auth_manager import AuthManager
from bot.logic.task_manager import TaskManager

router = Router()


async def _save_task_and_reply(
    callback: CallbackQuery,
    state: FSMContext,
    task_manager: TaskManager,
    auth_manager: AuthManager,
    deadline: datetime | None,
) -> None:
    """Создаёт задачу в базе и отправляет подтверждение пользователю."""
    data = await state.get_data()
    task_text = data.get("task_text", "")
    username = auth_manager.get_authenticated_username(callback.from_user.id)

    task = task_manager.add_task(
        text=task_text,
        username=username or "unknown",
        deadline=deadline,
    )
    deadline_info = (
        f"\nСрок: {deadline.strftime('%d.%m.%Y %H:%M')}" if deadline else ""
    )
    await callback.message.edit_text(
        f"✅ Задача #{task.id} добавлена.{deadline_info}"
    )
    await state.clear()
    await callback.answer()


def setup_task_handlers(
    task_manager: TaskManager,
    auth_manager: AuthManager,
) -> Router:
    """Регистрирует обработчики задач с зависимостями."""

    @router.message(Command("add"))
    async def cmd_add(message: Message, state: FSMContext) -> None:
        """Запускает добавление задачи для аутентифицированного пользователя."""
        if not auth_manager.is_user_authenticated(message.from_user.id):
            await message.answer(
                "🔒 Для добавления задачи необходимо войти: /login"
            )
            return
        await state.set_state(AddTaskStates.waiting_text)
        await message.answer("Введите текст новой задачи:")

    @router.message(AddTaskStates.waiting_text)
    async def process_task_text(message: Message, state: FSMContext) -> None:
        """Сохраняет текст задачи и показывает календарь для выбора срока."""
        task_text = message.text.strip()
        if not task_text:
            await message.answer("❌ Текст задачи не может быть пустым. Попробуйте снова:")
            return

        await state.update_data(task_text=task_text)
        await state.set_state(AddTaskStates.choosing_date)

        now = datetime.now()
        await message.answer(
            "📅 Выберите дату срока выполнения:",
            reply_markup=CalendarKeyboard.build(now.year, now.month),
        )

    @router.callback_query(
        AddTaskStates.choosing_date,
        F.data.startswith("cal:"),
    )
    async def process_calendar_callback(
        callback: CallbackQuery,
        state: FSMContext,
    ) -> None:
        """Обрабатывает нажатия в inline-календаре."""
        parts = callback.data.split(":")
        action = parts[1]

        if action == "ignore":
            await callback.answer()
            return

        if action in {"prev", "next"}:
            year, month = int(parts[2]), int(parts[3])
            await callback.message.edit_reply_markup(
                reply_markup=CalendarKeyboard.build(year, month),
            )
            await callback.answer()
            return

        if action == "skip":
            await _save_task_and_reply(
                callback, state, task_manager, auth_manager, deadline=None
            )
            return

        if action == "day":
            year, month, day = int(parts[2]), int(parts[3]), int(parts[4])
            await state.set_state(AddTaskStates.choosing_time)
            await callback.message.edit_text(
                f"📅 Дата: {day:02d}.{month:02d}.{year}\n🕐 Выберите час:",
                reply_markup=TimeKeyboard.build_hours(year, month, day),
            )
            await callback.answer()
            return

        await callback.answer()

    @router.callback_query(
        AddTaskStates.choosing_time,
        F.data.startswith("time:"),
    )
    async def process_time_callback(
        callback: CallbackQuery,
        state: FSMContext,
    ) -> None:
        """Обрабатывает выбор часа и минут."""
        parts = callback.data.split(":")
        action = parts[1]

        if action == "back":
            year, month = int(parts[2]), int(parts[3])
            await state.set_state(AddTaskStates.choosing_date)
            await callback.message.edit_text(
                "📅 Выберите дату срока выполнения:",
                reply_markup=CalendarKeyboard.build(year, month),
            )
            await callback.answer()
            return

        if action == "hour_back":
            year, month, day = int(parts[2]), int(parts[3]), int(parts[4])
            await callback.message.edit_text(
                f"📅 Дата: {day:02d}.{month:02d}.{year}\n🕐 Выберите час:",
                reply_markup=TimeKeyboard.build_hours(year, month, day),
            )
            await callback.answer()
            return

        if action == "hour":
            year, month, day, hour = (
                int(parts[2]),
                int(parts[3]),
                int(parts[4]),
                int(parts[5]),
            )
            await callback.message.edit_text(
                f"📅 {day:02d}.{month:02d}.{year}\n"
                f"🕐 Час: {hour:02d} — выберите минуты:",
                reply_markup=TimeKeyboard.build_minutes(year, month, day, hour),
            )
            await callback.answer()
            return

        if action == "minute":
            year, month, day, hour, minute = (
                int(parts[2]),
                int(parts[3]),
                int(parts[4]),
                int(parts[5]),
                int(parts[6]),
            )
            deadline = TimeKeyboard.build_datetime(year, month, day, hour, minute)
            await _save_task_and_reply(
                callback, state, task_manager, auth_manager, deadline=deadline
            )
            return

        await callback.answer()

    @router.message(Command("list"))
    async def cmd_list(message: Message) -> None:
        """Выводит список всех задач без требования аутентификации."""
        tasks = task_manager.get_all_tasks()
        text = task_manager.format_tasks_list_html(tasks)
        await message.answer(text, parse_mode="HTML")

    @router.message(Command("list_csv"))
    async def cmd_list_csv(message: Message) -> None:
        """Формирует CSV-файл со всеми задачами и отправляет пользователю."""
        tasks = task_manager.get_all_tasks()
        csv_content = task_manager.generate_csv(tasks)

        with tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".csv",
            delete=False,
            encoding="utf-8-sig",
            newline="",
        ) as temp_file:
            temp_file.write(csv_content)
            temp_path = temp_file.name

        try:
            document = FSInputFile(temp_path, filename="tasks.csv")
            await message.answer_document(
                document=document,
                caption=f"📄 Выгрузка задач ({len(tasks)} шт.)",
            )
        finally:
            os.remove(temp_path)

    return router
