# SteamPriceTrackerBot
Telegram бот для отслеживания изменений цен на игры в Steam.
Добавь игры в список — бот сообщит когда цена изменится.

## Структура проекта
bot.py          — точка входа
config.py       — конфигурация
handlers/       — обработчики команд и кнопок
services/       — Steam API и планировщик
database/       — работа с SQLite
tests/          — тесты для функций

# Основные библиотеки
aiogram - В общем для принятия, обработки и отправки сообщений пользователям телеграма
aiohttp - Для обращения к апи стима
aiosqlite - Для создание, ведения, редактирования БД
apscheduler - Для запуска функции в определнный интервал
pytest - Для проверки корректности работы функций

# Запуск и установка
## 1. Клонирование репозитория

Скопируйте проект на Ваш компьютер и перейдите в его директорию
```bash
git clone https://github.com
cd SteamBotForTrackGame
```

## 2. Запустите виртуально окружение и установите все нужные библиотеки
```bash
python -m venv venv
source venv/bin/activate  # Для Linux/macOS
venv\Scripts\activate     # Для Windows
pip install -r requirements.txt
```

## 3. В директории добавьте файл .env и вставьте в него токен Вашего бота
Пример: BOT_TOKEN=ваш_токен_от_botfather

## 4. Запустите проект 
```bash
python bot.py
```
















