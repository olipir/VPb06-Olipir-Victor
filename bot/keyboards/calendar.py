"""Inline-календарь и выбор времени для срока задачи."""

import calendar
from datetime import date, datetime
from typing import List, Tuple

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

MONTH_NAMES = [
    "Январь",
    "Февраль",
    "Март",
    "Апрель",
    "Май",
    "Июнь",
    "Июль",
    "Август",
    "Сентябрь",
    "Октябрь",
    "Ноябрь",
    "Декабрь",
]
WEEKDAY_NAMES = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]


class CalendarKeyboard:
    """Класс для построения inline-календаря выбора даты."""

    @staticmethod
    def _shift_month(year: int, month: int, delta: int) -> Tuple[int, int]:
        """Возвращает год и месяц со сдвигом на delta месяцев."""
        month += delta
        while month < 1:
            month += 12
            year -= 1
        while month > 12:
            month -= 12
            year += 1
        return year, month

    @staticmethod
    def build(year: int, month: int) -> InlineKeyboardMarkup:
        """Создаёт клавиатуру календаря для указанного месяца."""
        prev_year, prev_month = CalendarKeyboard._shift_month(year, month, -1)
        next_year, next_month = CalendarKeyboard._shift_month(year, month, 1)

        keyboard: List[List[InlineKeyboardButton]] = [
            [
                InlineKeyboardButton(
                    text="◀️",
                    callback_data=f"cal:prev:{prev_year}:{prev_month}",
                ),
                InlineKeyboardButton(
                    text=f"{MONTH_NAMES[month - 1]} {year}",
                    callback_data="cal:ignore",
                ),
                InlineKeyboardButton(
                    text="▶️",
                    callback_data=f"cal:next:{next_year}:{next_month}",
                ),
            ],
            [
                InlineKeyboardButton(text=day_name, callback_data="cal:ignore")
                for day_name in WEEKDAY_NAMES
            ],
        ]

        today = date.today()
        for week in calendar.monthcalendar(year, month):
            row: List[InlineKeyboardButton] = []
            for day in week:
                if day == 0:
                    row.append(
                        InlineKeyboardButton(text=" ", callback_data="cal:ignore")
                    )
                    continue

                day_date = date(year, month, day)
                label = str(day)
                if day_date == today:
                    label = f"•{day}•"

                row.append(
                    InlineKeyboardButton(
                        text=label,
                        callback_data=f"cal:day:{year}:{month}:{day}",
                    )
                )
            keyboard.append(row)

        keyboard.append(
            [
                InlineKeyboardButton(
                    text="🚫 Без срока",
                    callback_data="cal:skip",
                )
            ]
        )
        return InlineKeyboardMarkup(inline_keyboard=keyboard)


class TimeKeyboard:
    """Класс для построения inline-клавиатуры выбора времени."""

    @staticmethod
    def build_hours(year: int, month: int, day: int) -> InlineKeyboardMarkup:
        """Создаёт клавиатуру выбора часа для выбранной даты."""
        keyboard: List[List[InlineKeyboardButton]] = [
            [
                InlineKeyboardButton(
                    text=f"📅 {day:02d}.{month:02d}.{year} — выберите час",
                    callback_data="cal:ignore",
                )
            ]
        ]

        for hour_start in range(0, 24, 6):
            row = [
                InlineKeyboardButton(
                    text=f"{hour:02d}",
                    callback_data=f"time:hour:{year}:{month}:{day}:{hour}",
                )
                for hour in range(hour_start, min(hour_start + 6, 24))
            ]
            keyboard.append(row)

        keyboard.append(
            [
                InlineKeyboardButton(
                    text="⬅️ Назад к календарю",
                    callback_data=f"time:back:{year}:{month}",
                )
            ]
        )
        return InlineKeyboardMarkup(inline_keyboard=keyboard)

    @staticmethod
    def build_minutes(
        year: int,
        month: int,
        day: int,
        hour: int,
    ) -> InlineKeyboardMarkup:
        """Создаёт клавиатуру выбора минут для выбранных даты и часа."""
        keyboard: List[List[InlineKeyboardButton]] = [
            [
                InlineKeyboardButton(
                    text=f"🕐 {day:02d}.{month:02d}.{year} {hour:02d}:__ — выберите минуты",
                    callback_data="cal:ignore",
                )
            ]
        ]

        for minute_start in range(0, 60, 10):
            row = [
                InlineKeyboardButton(
                    text=f"{minute:02d}",
                    callback_data=f"time:minute:{year}:{month}:{day}:{hour}:{minute}",
                )
                for minute in range(minute_start, minute_start + 10)
            ]
            keyboard.append(row)

        keyboard.append(
            [
                InlineKeyboardButton(
                    text="⬅️ Назад к выбору часа",
                    callback_data=f"time:hour_back:{year}:{month}:{day}",
                )
            ]
        )
        return InlineKeyboardMarkup(inline_keyboard=keyboard)

    @staticmethod
    def build_datetime(year: int, month: int, day: int, hour: int, minute: int) -> datetime:
        """Собирает объект datetime из выбранных компонентов даты и времени."""
        return datetime(year, month, day, hour, minute)
