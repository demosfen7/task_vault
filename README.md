# Хранитель задач — Telegram-бот

Минималистичный бот для быстрого сохранения задач. Отправь текст — задача сохранена. Выбери категорию, установи напоминание, получи вопрос о статусе в нужное время.

## Стек

- Python 3.11+
- [aiogram 3.x](https://docs.aiogram.dev/) — async Telegram Bot Framework
- SQLite + SQLAlchemy 2 (async) + aiosqlite
- pydantic-settings — конфигурация через `.env`

## Создание бота через BotFather

1. Открой Telegram и найди [@BotFather](https://t.me/BotFather).
2. Отправь `/newbot` и следуй инструкциям.
3. Скопируй полученный **токен** — он понадобится в следующем шаге.

## Настройка

```bash
# Скопируй шаблон конфигурации
cp .env.example .env

# Открой .env и вставь токен бота
BOT_TOKEN=123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11
```

## Установка зависимостей

```bash
python -m venv venv

# Linux / macOS
source venv/bin/activate

# Windows
venv\Scripts\activate

pip install -r requirements.txt
```

## Запуск локально

```bash
python run.py
```

База данных `data/tasks.db` создаётся автоматически при первом запуске.

## Запуск на VPS

### Systemd (рекомендуется)

Создай файл `/etc/systemd/system/taskkeeper.service`:

```ini
[Unit]
Description=Хранитель задач Telegram Bot
After=network.target

[Service]
Type=simple
User=your_user
WorkingDirectory=/path/to/telegram_task_keeper_bot
ExecStart=/path/to/venv/bin/python run.py
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable taskkeeper
sudo systemctl start taskkeeper
sudo systemctl status taskkeeper
```

### Ручной запуск в фоне

```bash
nohup python run.py > bot.log 2>&1 &
```

## Команды бота

| Команда | Описание |
|---------|----------|
| `/start` | Приветствие и краткое описание |
| `/help` | Справка по командам |
| `/list` | Показать активные задачи (с фильтром по категории) |
| `/done` | Показать выполненные задачи |
| `/cancel` | Отменить текущее действие |

## Пример использования

1. Напиши боту: `Купить молоко`
2. Бот: «Задача сохранена. К какой категории отнести?»
3. Нажми `Купить`.
4. Введи `/list` → выбери `Купить` → выбери задачу → выбери `30 мин`.
5. Через 30 минут бот спросит: «Задача: Купить молоко. Что отметить?»
6. Нажми `Выполнено`.

## Структура проекта

```
telegram_task_keeper_bot/
├── app/
│   ├── bot.py              # Точка входа, диспетчер
│   ├── config.py           # Настройки из .env
│   ├── handlers/           # Обработчики команд и сообщений
│   ├── keyboards/          # Inline-клавиатуры
│   ├── services/           # Бизнес-логика
│   ├── db/                 # Модели, сессия, репозиторий
│   ├── states/             # FSM-состояния
│   └── utils/              # Форматирование, перечисления
├── data/
│   └── tasks.db            # SQLite база (создаётся автоматически)
├── .env.example
├── requirements.txt
└── run.py
```
