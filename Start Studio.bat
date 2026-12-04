@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  python -B character-portal/server.py --host 127.0.0.1 --port 8080 --author-keys 1500 --launch-file character-portal/.runtime/author-launch.json
) else (
  py -3 -B character-portal/server.py --host 127.0.0.1 --port 8080 --author-keys 1500 --launch-file character-portal/.runtime/author-launch.json
)
pause
