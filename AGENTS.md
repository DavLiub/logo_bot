# Repository Guidelines

## Project Structure & Module Organization
The bot lives under `src/` and is organized by feature and platform layer. Entry point is `src/bot.py`, with configuration in `src/config.py`, data access in `src/db.py`, and conversation state definitions in `src/states.py`. Handlers are grouped in `src/handlers/` (e.g., `start.py`, `topics.py`), keyboards in `src/keyboards/`, and text content in `src/texts/`. Runtime data (SQLite) is expected under `./data/` (see `DB_PATH` in `.env`).

## Build, Test, and Development Commands
- `python -m venv .venv` and `.venv\Scripts\Activate.ps1` create/activate a local virtualenv.
- `pip install -r requirements.txt` installs dependencies (`aiogram`, `python-dotenv`).
- `python -m src.bot` runs the bot locally.
- `docker compose up --build` builds and runs the container using `Dockerfile` and `docker-compose.yml`.

## Coding Style & Naming Conventions
Use standard Python style: 4-space indentation, `snake_case` for functions and variables, `PascalCase` for classes, and module filenames matching their purpose (e.g., `handlers/screening.py`). Keep handler logic small and delegate shared logic to `src/utils/`. No formatter or linter is configured; keep changes readable and consistent with existing files.

## Testing Guidelines
There is no test suite or framework configured in this repository. If you add tests, place them under a new `tests/` directory, name files `test_*.py`, and document the runner command in `README.md`.

## Commit & Pull Request Guidelines
Git history uses short, imperative commit messages (e.g., `Add optional no-DB mode`, `Initial MVP bot`) without scopes. Follow that pattern. For pull requests, include a brief description, list config changes (`.env` keys), and note any new commands or data migrations. Screenshots are not required for bot-only changes.

## Security & Configuration Tips
Do not commit secrets. Copy `.env.example` to `.env` and fill in `BOT_TOKEN`, `ADMIN_CHAT_ID`, and database settings. When using Docker, bind-mount `./data` to persist SQLite state.
