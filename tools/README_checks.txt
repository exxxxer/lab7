Команды для проверки лабораторной №7:
1) uv lock
2) uv sync
3) docker compose up -d        [если установлен Docker Desktop]
4) uv run uvicorn app.main:app --reload
5) открыть /docs и /demo
6) uv run pytest -q
7) uv run python tools/demo_requests.py
8) git log --oneline

Примечание: вместо Redis можно временно установить STORAGE_BACKEND=memory
(деморежим не подтверждает пункт с Redis и TTL).
