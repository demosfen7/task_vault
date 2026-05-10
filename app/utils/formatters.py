from app.db.models import Task

PAGE_SIZE = 20


def format_task_list(tasks: list[Task], category: str) -> str:
    if not tasks:
        return "Задач нет."

    lines = [f"Категория: {category}\n"] if category != "Все" else ["Активные задачи:\n"]
    for i, task in enumerate(tasks[:PAGE_SIZE], start=1):
        status_mark = ""
        if task.status == "in_progress":
            status_mark = " ⏳"
        elif task.status == "postponed":
            status_mark = " ⏸"
        lines.append(f"{i}. {task.text}{status_mark}")

    lines.append("\nВыбери номер задачи, чтобы отметить её.")
    return "\n".join(lines)


def format_done_list(tasks: list[Task]) -> str:
    if not tasks:
        return "Выполненных задач нет."

    lines = ["Выполненные задачи:\n"]
    for i, task in enumerate(tasks[:PAGE_SIZE], start=1):
        lines.append(f"{i}. {task.text}")

    lines.append("\nВыбери номер задачи, если хочешь удалить её.")
    return "\n".join(lines)


def format_task_detail(task: Task) -> str:
    return f"Задача: {task.text}\nКатегория: {task.category}"


def format_followup(task: Task) -> str:
    return f"Задача: {task.text}\n\nЧто отметить?"
