@echo off
cd /d "%~dp0"
echo CampusVote - local demo setup
if not exist ".venv\Scripts\python.exe" (
  py -3.13 -m venv .venv
  if errorlevel 1 goto fail
)
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto fail
".venv\Scripts\python.exe" manage.py migrate
if errorlevel 1 goto fail
".venv\Scripts\python.exe" manage.py create_sample_data --if-empty
if errorlevel 1 goto fail
echo Open http://127.0.0.1:8000
echo Use Ctrl+C to stop the server.
".venv\Scripts\python.exe" manage.py runserver 127.0.0.1:8000
exit /b
:fail
echo Setup failed. Read the message above and see README.md.
pause
exit /b 1
