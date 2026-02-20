@echo off
title WISE PROFIT - Health Check
color 0E

echo.
echo  ====================================================
echo     WISE PROFIT - TROUBLESHOOTING & HEALTH CHECK
echo  ====================================================
echo.

cd /d "%~dp0"

echo  [CHECKING SYSTEM]
echo  -----------------
echo.

:: Check Python
echo  Python:
python --version 2>nul
if errorlevel 1 (
    echo    [X] NOT INSTALLED - Get it from python.org
) else (
    echo    [OK]
)

:: Check Node
echo.
echo  Node.js:
if exist "C:\Program Files\nodejs\node.exe" (
    "C:\Program Files\nodejs\node.exe" --version
    echo    [OK]
) else (
    node --version 2>nul
    if errorlevel 1 (
        echo    [X] NOT INSTALLED - Get it from nodejs.org
    ) else (
        echo    [OK]
    )
)

:: Check key Python packages
echo.
echo  Python Packages:
python -c "import flask; print('   Flask:', flask.__version__)" 2>nul || echo    [X] Flask NOT installed
python -c "import ccxt; print('   CCXT:', ccxt.__version__)" 2>nul || echo    [X] CCXT NOT installed
python -c "import pandas; print('   Pandas:', pandas.__version__)" 2>nul || echo    [X] Pandas NOT installed

:: Check if frontend is built
echo.
echo  Frontend:
if exist "frontend\node_modules" (
    echo    [OK] Dependencies installed
) else (
    echo    [X] Run SETUP.bat to install frontend
)

:: Check .env file
echo.
echo  Configuration:
if exist ".env" (
    echo    [OK] .env file exists
) else (
    echo    [!] No .env file - Configure API keys in dashboard
)

:: Check ports
echo.
echo  Checking Ports...
netstat -ano | findstr ":5000" >nul 2>&1
if not errorlevel 1 (
    echo    [!] Port 5000 in use - API server may be running
) else (
    echo    [OK] Port 5000 available
)

netstat -ano | findstr ":3000" >nul 2>&1
if not errorlevel 1 (
    echo    [!] Port 3000 in use - Dashboard may be running
) else (
    echo    [OK] Port 3000 available
)

echo.
echo  ====================================================
echo     COMMON FIXES
echo  ====================================================
echo.
echo  1. "Module not found" errors:
echo     Run: pip install -r requirements.txt
echo.
echo  2. "npm not recognized":
echo     Install Node.js from nodejs.org
echo.
echo  3. Dashboard crashes:
echo     - Close all terminals
echo     - Delete frontend\node_modules
echo     - Run SETUP.bat again
echo.
echo  4. API errors:
echo     - Check your Binance API keys
echo     - Make sure API has trade permissions
echo     - Enable IP whitelist on Binance
echo.
echo  5. Port already in use:
echo     - Close other terminals running the bot
echo     - Or change port in api_server.py
echo.
echo  ====================================================
echo.
pause
