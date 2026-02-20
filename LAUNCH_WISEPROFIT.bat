@echo off
title WISE PROFIT - LAUNCHER
color 0A

echo.
echo  ====================================================
echo     WISE PROFIT - SYSTEM LAUNCHER
echo     Institutional Grade Autonomous Trading Suite
echo  ====================================================
echo.

:: Navigate to project directory
cd /d "%~dp0"

:: 1. Environment Check
echo  [1/4] Checking Environment...
python --version >nul 2>&1
if errorlevel 1 (
    echo  [ERROR] Python found. Please install Python 3.10+
    pause
    exit /b 1
)

:: Check for NPM in PATH first
call npm --version >nul 2>&1
if not errorlevel 1 (
    set "NPM_CMD=npm"
) else (
    :: Fallback to common paths
    if exist "C:\Program Files\nodejs\npm.cmd" (
        set "NPM_CMD=C:\Program Files\nodejs\npm.cmd"
    ) else if exist "C:\Program Files (x86)\nodejs\npm.cmd" (
        set "NPM_CMD=C:\Program Files (x86)\nodejs\npm.cmd"
    ) else (
        echo  [ERROR] Node.js/NPM not found.
        echo  Please install Node.js from nodejs.org
        pause
        exit /b 1
    )
)

:: 2. Dependencies Check
if not exist "frontend\node_modules" (
    echo  [SETUP] First run detected. Installing Frontend Dependencies...
    cd frontend
    call "%NPM_CMD%" install
    cd ..
)

if not exist ".deps_installed" (
    echo  [SETUP] Installing Backend Dependencies...
    pip install -r requirements.txt
    pip install flask-cors
    echo. > .deps_installed
)

echo.
echo  [2/4] Launching API Server...
start "WISE PROFIT - API SERVER" python api_server.py

echo  [3/4] Launching Bot Engine...
start "WISE PROFIT - BOT ENGINE (WATCHDOG)" python watchdog.py

echo  [4/4] Launching Dashboard...
cd frontend
:: Wait for API to initialize (avoids ECONNREFUSED)
timeout /t 5 /nobreak >nul
start "WISE PROFIT - DASHBOARD" "%NPM_CMD%" run dev
cd ..

:: Wait for frontend to compile
echo.
echo  Waiting for system startup...
timeout /t 8 /nobreak >nul

:: Open Browser
echo.
echo  Opening Dashboard...
start http://localhost:3000

echo.
echo  ====================================================
echo     SYSTEM LIVE
echo  ====================================================
echo     - API Server: Running
echo     - Bot Engine: Running (Autonomous)
echo     - Dashboard:  Running
echo  ====================================================
echo.
echo  Do not close the popup windows.
echo  Press any key to STOP ALL services...
pause >nul

:: Stop all
taskkill /FI "WINDOWTITLE eq WISE PROFIT*" /T /F >nul 2>&1
echo  [STOPPED] All services terminated.
