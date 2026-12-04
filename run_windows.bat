@echo off
chcp 65001 >nul
cd /d "%~dp0"

where uv >nul 2>&1
if errorlevel 1 (
  echo uv не найден. Установите: https://docs.astral.sh/uv/
  pause
  exit /b 1
)

if not exist .env copy .env.example .env >nul

echo Проверка зависимостей uv...
uv sync
if errorlevel 1 (
  echo Не удалось установить зависимости.
  pause
  exit /b 1
)

echo.
echo Для режима Redis нужен запущенный сервер Redis на 127.0.0.1:6379.
echo Docker Desktop: docker compose up -d
echo Если Redis недоступен, запустите в демонстрационном режиме:
echo set STORAGE_BACKEND=memory ^& uv run uvicorn app.main:app --reload
echo.
echo Swagger UI: http://127.0.0.1:8000/docs
echo WebSocket demo: http://127.0.0.1:8000/demo
echo.
uv run uvicorn app.main:app --reload
pause
