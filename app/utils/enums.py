from enum import Enum


class TaskStatus(str, Enum):
    ACTIVE = "active"
    IN_PROGRESS = "in_progress"
    POSTPONED = "postponed"
    DONE = "done"
    DELETED = "deleted"


class Category(str, Enum):
    ALL = "Все"
    HOME = "Дом"
    BUY = "Купить"
    WORK = "Работа"
    PERSONAL = "Личное"
    OTHER = "Другое"


ACTIVE_CATEGORIES = [
    Category.HOME,
    Category.BUY,
    Category.WORK,
    Category.PERSONAL,
    Category.OTHER,
]

LIST_FILTER_CATEGORIES = [Category.ALL] + ACTIVE_CATEGORIES


class ReminderInterval(str, Enum):
    MIN_15 = "15 мин"
    MIN_30 = "30 мин"
    HOUR_1 = "1 час"
    HOUR_3 = "3 часа"
    TODAY = "Сегодня"
    TOMORROW = "Завтра"
    NONE = "Без напоминания"


class HistoryAction(str, Enum):
    CREATED = "created"
    CATEGORY_SET = "category_set"
    SELECTED = "selected"
    FOLLOWUP_SET = "followup_set"
    STATUS_IN_PROGRESS = "status_in_progress"
    STATUS_POSTPONED = "status_postponed"
    STATUS_DONE = "status_done"
    DELETED = "deleted"
