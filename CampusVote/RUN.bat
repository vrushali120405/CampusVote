@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Run START_DEMO.bat first or follow README.md for legacy data.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" manage.py migrate
if errorlevel 1 (
  pause
  exit /b 1
)
echo Open http://127.0.0.1:8000
".venv\Scripts\python.exe" manage.py runserver 127.0.0.1:8000
