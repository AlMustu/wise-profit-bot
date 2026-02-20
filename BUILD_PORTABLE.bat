@echo off
REM ========================================================================
REM WiseProfit Portable Package Builder
REM Creates a fully self-contained package that can be copied to USB
REM and run on any Windows PC without installation
REM ========================================================================

title WiseProfit - Building Portable Package
color 0A

echo.
echo ============================================================
echo   WiseProfit Portable Package Builder
echo   Creating USB-ready standalone package...
echo ============================================================
echo.

REM Configuration
set "SOURCE_DIR=%~dp0"
set "DIST_DIR=%~dp0dist\WiseProfit_Portable"
set "PYTHON_EMBED_URL=https://www.python.org/ftp/python/3.11.7/python-3.11.7-embed-amd64.zip"
set "GET_PIP_URL=https://bootstrap.pypa.io/get-pip.py"

REM Clean previous build
if exist "%DIST_DIR%" (
    echo [1/8] Cleaning previous build...
    rmdir /s /q "%DIST_DIR%"
)

REM Create directory structure
echo [2/8] Creating folder structure...
mkdir "%DIST_DIR%"
mkdir "%DIST_DIR%\python"
mkdir "%DIST_DIR%\app"
mkdir "%DIST_DIR%\app\frontend"
mkdir "%DIST_DIR%\data"

REM Download embedded Python
echo [3/8] Downloading portable Python 3.11...
powershell -Command "& {Invoke-WebRequest -Uri '%PYTHON_EMBED_URL%' -OutFile '%DIST_DIR%\python\python_embed.zip'}" 2>nul
if not exist "%DIST_DIR%\python\python_embed.zip" (
    echo [!] Could not download Python. Using system Python fallback...
    goto :copy_app
)

REM Extract Python
echo [4/8] Extracting Python...
powershell -Command "& {Expand-Archive -Path '%DIST_DIR%\python\python_embed.zip' -DestinationPath '%DIST_DIR%\python' -Force}"
del "%DIST_DIR%\python\python_embed.zip"

REM Enable pip in embedded Python (modify python311._pth)
echo import site >> "%DIST_DIR%\python\python311._pth"

REM Download get-pip
echo [5/8] Installing pip...
powershell -Command "& {Invoke-WebRequest -Uri '%GET_PIP_URL%' -OutFile '%DIST_DIR%\python\get-pip.py'}" 2>nul
"%DIST_DIR%\python\python.exe" "%DIST_DIR%\python\get-pip.py" --no-warn-script-location 2>nul
del "%DIST_DIR%\python\get-pip.py"

:copy_app
REM Copy application files
echo [6/8] Copying application files...

REM Core Python files
xcopy /E /I /Y "%SOURCE_DIR%src" "%DIST_DIR%\app\src" >nul
xcopy /E /I /Y "%SOURCE_DIR%tests" "%DIST_DIR%\app\tests" >nul
xcopy /E /I /Y "%SOURCE_DIR%user_strategies" "%DIST_DIR%\app\user_strategies" >nul
xcopy /E /I /Y "%SOURCE_DIR%scripts" "%DIST_DIR%\app\scripts" >nul 2>nul
xcopy /E /I /Y "%SOURCE_DIR%logs" "%DIST_DIR%\app\logs" >nul 2>nul

REM Pre-built frontend (dist folder)
if exist "%SOURCE_DIR%frontend\dist" (
    xcopy /E /I /Y "%SOURCE_DIR%frontend\dist" "%DIST_DIR%\app\frontend\dist" >nul
) else (
    echo [!] Frontend not built. Building now...
    cd "%SOURCE_DIR%frontend"
    call npm run build
    xcopy /E /I /Y "%SOURCE_DIR%frontend\dist" "%DIST_DIR%\app\frontend\dist" >nul
)

REM Main application files
copy /Y "%SOURCE_DIR%api_server.py" "%DIST_DIR%\app\" >nul
copy /Y "%SOURCE_DIR%watchdog.py" "%DIST_DIR%\app\" >nul
copy /Y "%SOURCE_DIR%run_backtest.py" "%DIST_DIR%\app\" >nul
copy /Y "%SOURCE_DIR%requirements.txt" "%DIST_DIR%\app\" >nul
copy /Y "%SOURCE_DIR%runtime_settings.json" "%DIST_DIR%\app\" >nul 2>nul
copy /Y "%SOURCE_DIR%README.md" "%DIST_DIR%\app\" >nul
copy /Y "%SOURCE_DIR%QUICKSTART.md" "%DIST_DIR%\app\" >nul
copy /Y "%SOURCE_DIR%TROUBLESHOOTING.md" "%DIST_DIR%\app\" >nul

REM Config template (don't copy actual .env with API keys!)
copy /Y "%SOURCE_DIR%.env.example" "%DIST_DIR%\app\.env.example" >nul

REM Install dependencies into portable Python
echo [7/8] Installing Python dependencies...
if exist "%DIST_DIR%\python\python.exe" (
    "%DIST_DIR%\python\python.exe" -m pip install --no-warn-script-location -r "%DIST_DIR%\app\requirements.txt" 2>nul
) else (
    echo [!] Skipping pip install (using system Python fallback)
)

REM Create launcher scripts
echo [8/8] Creating launcher scripts...

REM Main launcher
(
echo @echo off
echo title WiseProfit Trading Bot
echo color 0A
echo.
echo echo ============================================================
echo echo   WiseProfit Trading Bot - Portable Edition
echo echo ============================================================
echo echo.
echo.
echo REM Check for .env
echo if not exist "%%~dp0app\.env" ^(
echo     echo [!] No .env file found. Creating from template...
echo     copy "%%~dp0app\.env.example" "%%~dp0app\.env" ^>nul
echo     echo.
echo     echo [IMPORTANT] Please edit app\.env with your API keys before running!
echo     echo Opening .env file for editing...
echo     notepad "%%~dp0app\.env"
echo     echo.
echo     pause
echo     exit /b
echo ^)
echo.
echo REM Determine Python path
echo set "PYTHON_PATH=%%~dp0python\python.exe"
echo if not exist "%%PYTHON_PATH%%" set "PYTHON_PATH=python"
echo.
echo echo Starting WiseProfit...
echo echo.
echo.
echo cd /d "%%~dp0app"
echo.
echo REM Start API Server
echo start "WiseProfit API" cmd /k "%%PYTHON_PATH%%" api_server.py
echo.
echo timeout /t 3 /nobreak ^>nul
echo.
echo REM Start Trading Bot
echo start "WiseProfit Bot" cmd /k "%%PYTHON_PATH%%" watchdog.py
echo.
echo timeout /t 2 /nobreak ^>nul
echo.
echo REM Open Dashboard
echo echo Opening dashboard in browser...
echo start http://localhost:5000
echo.
echo echo.
echo echo ============================================================
echo echo   WiseProfit is running!
echo echo   - API Server: http://localhost:5000
echo echo   - Press Ctrl+C in terminal windows to stop
echo echo ============================================================
echo echo.
echo pause
) > "%DIST_DIR%\START_WISEPROFIT.bat"

REM Stop script
(
echo @echo off
echo echo Stopping WiseProfit processes...
echo taskkill /f /im python.exe 2^>nul
echo taskkill /f /im python3.exe 2^>nul
echo echo Done.
echo pause
) > "%DIST_DIR%\STOP_WISEPROFIT.bat"

REM First-time setup script
(
echo @echo off
echo title WiseProfit - First Time Setup
echo color 0E
echo.
echo echo ============================================================
echo echo   WiseProfit First-Time Setup
echo echo ============================================================
echo echo.
echo.
echo REM Check for embedded Python
echo if exist "%%~dp0python\python.exe" ^(
echo     echo [OK] Portable Python found.
echo     set "PYTHON_PATH=%%~dp0python\python.exe"
echo ^) else ^(
echo     echo [!] Portable Python not found. Checking system Python...
echo     where python ^>nul 2^>^&1
echo     if errorlevel 1 ^(
echo         echo [ERROR] Python not found! Please install Python 3.10+ from python.org
echo         pause
echo         exit /b 1
echo     ^)
echo     echo [OK] System Python found.
echo     set "PYTHON_PATH=python"
echo ^)
echo.
echo echo.
echo echo Installing dependencies...
echo "%%PYTHON_PATH%%" -m pip install -r "%%~dp0app\requirements.txt"
echo.
echo echo.
echo echo ============================================================
echo echo   Setup Complete!
echo echo   Run START_WISEPROFIT.bat to launch the bot.
echo echo ============================================================
echo pause
) > "%DIST_DIR%\FIRST_TIME_SETUP.bat"

REM Create README for portable version
(
echo # WiseProfit Trading Bot - Portable Edition
echo.
echo ## Quick Start
echo.
echo 1. **First Time Only:** Run `FIRST_TIME_SETUP.bat`
echo 2. **Configure:** Edit `app\.env` with your exchange API keys
echo 3. **Launch:** Run `START_WISEPROFIT.bat`
echo 4. **Access:** Open http://localhost:5000 in your browser
echo.
echo ## Files
echo.
echo - `START_WISEPROFIT.bat` - Launch the trading bot
echo - `STOP_WISEPROFIT.bat` - Stop all bot processes  
echo - `FIRST_TIME_SETUP.bat` - Install dependencies ^(first time only^)
echo - `app\` - Application files
echo - `python\` - Portable Python ^(if downloaded^)
echo.
echo ## Configuration
echo.
echo Edit `app\.env` to configure:
echo - Exchange API keys ^(BINANCE_API_KEY, BINANCE_SECRET^)
echo - Trading parameters
echo - Risk settings
echo.
echo ## Requirements
echo.
echo - Windows 10/11 ^(64-bit^)
echo - Internet connection for live trading
echo - Exchange API keys with trading permissions
echo.
echo ## Support
echo.
echo See `app\TROUBLESHOOTING.md` for common issues.
) > "%DIST_DIR%\README.txt"

echo.
echo ============================================================
echo   Build Complete!
echo ============================================================
echo.
echo Portable package created at:
echo   %DIST_DIR%
echo.
echo To use:
echo   1. Copy the WiseProfit_Portable folder to USB
echo   2. On target PC: Run FIRST_TIME_SETUP.bat (once)
echo   3. Configure app\.env with your API keys
echo   4. Run START_WISEPROFIT.bat
echo.
echo ============================================================
echo.

REM Open the dist folder
explorer "%DIST_DIR%"

pause
