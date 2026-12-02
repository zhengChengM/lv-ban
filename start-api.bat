@echo off
setlocal
cd /d "%~dp0API"

rem Prefer the bundled portable Python, fall back to system python
set "PY=%~dp0API\.runtime\python\python.exe"
if not exist "%PY%" set "PY=python"

rem Free port 8000 if a previous run is still holding it
for /f "tokens=5" %%A in ('netstat -ano ^| findstr ":8000 " ^| findstr LISTENING') do (
  echo [!] Port 8000 in use by PID %%A, stopping it ...
  taskkill /F /PID %%A >nul 2>&1
  timeout /t 1 /nobreak >nul
)

echo ==========================================
echo   Lvban API  -  http://127.0.0.1:8000
echo   Docs       -  http://127.0.0.1:8000/docs
echo   Python     -  %PY%
echo ==========================================
echo.

"%PY%" -m uvicorn app.main:app --host 127.0.0.1 --port 8000

echo.
echo [!] API server stopped.
pause
