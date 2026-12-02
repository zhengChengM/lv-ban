@echo off
setlocal
cd /d "%~dp0"

echo ================================================
echo   Lvban - One-click launcher
echo   DB   : 127.0.0.1:3306 (MySQL 8.0)
echo   API  : http://127.0.0.1:8000
echo   PC   : http://localhost:5180
echo   APP  : http://localhost:5175
echo ================================================
echo.

rem ---------- Step 1: free ports ----------
echo [*] Checking ports 8000 / 5180 / 5175 ...
for %%P in (8000 5180 5175) do (
  for /f "tokens=5" %%A in ('netstat -ano ^| findstr ":%%P" ^| findstr LISTENING') do (
    echo     Killing PID %%A on port %%P
    taskkill /F /PID %%A >nul 2>&1
  )
)
echo.

rem ---------- Step 2: launch each service in its own window ----------
echo [*] Starting MySQL (port 3306) ...
start "Lvban MySQL - 3306" "%~dp0start-mysql.bat"

echo [*] Waiting for MySQL to be ready ...
timeout /t 5 /nobreak >nul

echo [*] Starting Lvban API (backend, port 8000) ...
start "Lvban API - 8000" "%~dp0start-api.bat"

echo [*] Waiting for API to be ready ...
timeout /t 3 /nobreak >nul

echo [*] Starting PC admin (port 5180) ...
start "Lvban PC - 5180" "%~dp0start-pc.bat"

echo [*] Starting APP H5 (port 5175) ...
start "Lvban APP - 5175" "%~dp0start-app.bat"

echo.
echo [*] Waiting for dev servers ...
timeout /t 8 /nobreak >nul

rem ---------- Step 3: open browser tabs ----------
echo [*] Opening browser ...
start "" http://localhost:5180
start "" http://localhost:5175
start "" http://127.0.0.1:8000/docs

echo.
echo ================================================
echo   All services launched.
echo   Close each console window to stop that service.
echo ================================================
pause
