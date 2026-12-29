@echo off
chcp 65001 >nul
title Procurement Helper
cd /d "%~dp0"

if not exist "venv\Scripts\python.exe" (
    echo [ОШИБКА] Не найден venv. Создай: python -m venv venv
    echo затем: venv\Scripts\pip.exe install -r requirements.txt
    pause
    exit /b 1
)
venv\Scripts\python.exe -c "import sqlalchemy, uvicorn, fastapi" 2>nul
if errorlevel 1 (
    echo Зависимости не найдены, ставлю...
    venv\Scripts\python.exe -m pip install -r requirements.txt
)

echo Проверяю демо-данные...
venv\Scripts\python.exe -m app.seed

echo Открываю Swagger: http://127.0.0.1:8000/docs
start "" "http://127.0.0.1:8000/docs"

echo Запускаю сервер... Ctrl+C - остановить.
venv\Scripts\python.exe -m uvicorn app.main:app --reload

echo.
echo Сервер остановился, код %errorlevel%. Текст ошибки выше.
pause