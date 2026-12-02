@echo off
setlocal
set "MYSQL_HOME=C:\lvban-mysql"
set "MYSQL_CONF=C:\Users\z1309\.local\share\lvban-mysql\my.ini"

rem Skip if port 3306 is already serving
netstat -ano | findstr ":3306 " | findstr LISTENING >nul
if not errorlevel 1 (
  echo [*] MySQL already running on 127.0.0.1:3306
  exit /b 0
)

if not exist "%MYSQL_HOME%\bin\mysqld.exe" (
  echo [!] MySQL not found at %MYSQL_HOME%
  pause
  exit /b 1
)

echo ==========================================
echo   Lvban MySQL 8.0  -  http://127.0.0.1:3306
echo   Home             -  %MYSQL_HOME%
echo   Config           -  %MYSQL_CONF%
echo ==========================================
echo.

"%MYSQL_HOME%\bin\mysqld.exe" --defaults-file="%MYSQL_CONF%" --console

echo.
echo [!] MySQL server stopped.
pause
