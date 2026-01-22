# Ask a Speech Therapist (MVP)

Телеграм-бот для родителей: безопасные образовательные подсказки, без диагнозов, с возможностью записаться на консультацию.

## Как создать бота в BotFather
1) Откройте @BotFather в Telegram.
2) Отправьте команду `/newbot` и следуйте инструкциям.
3) Сохраните выданный токен.

## Настройка .env
1) Скопируйте `.env.example` в `.env`.
2) Заполните:
   - `BOT_TOKEN` — токен от BotFather.
   - `ADMIN_CHAT_ID` — ваш Telegram ID (куда слать заявки). Его можно узнать у @userinfobot.
   - `DB_PATH` — путь к SQLite базе (например `./data/bot.db`).
   - `USE_DB` — `true` (по умолчанию) или `false` для отладки без базы.

## Запуск локально (venv)
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m src.bot
```

## Запуск в Docker (опционально)
```powershell
docker compose up --build
```

## Структура
```
src/
  bot.py
  config.py
  db.py
  keyboards/
  handlers/
  states.py
  texts/
  utils/
```
