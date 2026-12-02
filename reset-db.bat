@echo off
setlocal
cd /d "%~dp0API"

set "PY=%~dp0API\.runtime\python\python.exe"
if not exist "%PY%" set "PY=python"

echo ==========================================
echo   Reset demo database
echo   - drop all tables
echo   - re-create schema
echo   - write seed data
echo ==========================================
echo.
set /p ok=Continue? (Y/N):
if /i not "%ok%"=="Y" (
  echo Cancelled.
  pause
  exit /b 0
)

echo.
"%PY%" -m app.db.seed --reset

echo.
echo Done. Restart the API server to apply.
pause
