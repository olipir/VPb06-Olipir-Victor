"""Состояния конечного автомата для диалогов бота."""

from aiogram.fsm.state import State, StatesGroup


class LoginStates(StatesGroup):
    """Состояния процесса аутентификации пользователя."""

    waiting_username = State()
    waiting_password = State()


class AddTaskStates(StatesGroup):
    """Состояния процесса добавления новой задачи."""

    waiting_text = State()
    choosing_date = State()
    choosing_time = State()


class AdminLoginStates(StatesGroup):
    """Состояния входа администратора."""

    waiting_password = State()


class AdminUserAddStates(StatesGroup):
    """Состояния добавления пользователя администратором."""

    waiting_username = State()
    waiting_password = State()


class AdminUserDelStates(StatesGroup):
    """Состояния удаления пользователя администратором."""

    waiting_username = State()


class AdminUserEditStates(StatesGroup):
    """Состояния редактирования пароля пользователя."""

    waiting_username = State()
    waiting_password = State()


class AdminCompleteStates(StatesGroup):
    """Состояния отметки задачи как выполненной."""

    waiting_task_id = State()
