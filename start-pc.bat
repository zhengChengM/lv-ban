@echo off
setlocal
cd /d "%~dp0PC"

rem Free port 5180 if a previous run is still holding it
for /f "tokens=5" %%A in ('netstat -ano ^| findstr ":5180 " ^| findstr LISTENING') do (
  echo [!] Port 5180 in use by PID %%A, stopping it ...
  taskkill /F /PID %%A >nul 2>&1
  timeout /t 1 /nobreak >nul
)

rem Pre-clean stale Vite temp files that can cause EPERM on Windows
del /q "vite.config.*.mjs" 2>nul
rmdir /s /q "node_modules\.vite" 2>nul

rem Force Vite to load config via native ESM import instead of esbuild bundling.
rem Native load does NOT write .timestamp-*.mjs next to vite.config.js, avoiding
rem the Defender-triggered EPERM that would otherwise block dev server start.
set VITE_CONFIG_LOADER=native

where npm >nul 2>nul
if errorlevel 1 (
  echo [!] npm not found. Please install Node.js 18+ first.
  pause
  exit /b 1
)

if not exist node_modules (
  echo [*] Installing PC dependencies ...
  call npm install
)

echo ==========================================
echo   Lvban PC Admin  -  http://localhost:5180
echo ==========================================
echo.

call npm run dev

echo.
echo [!] PC dev server stopped.
pause
