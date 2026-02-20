@echo off
title WiseProfit - Package Builder
color 0B

echo.
echo  ╔═══════════════════════════════════════════════════════════╗
echo  ║           WISEPROFIT - DISTRIBUTION PACKAGER              ║
echo  ║                     Version 2.0                           ║
echo  ╚═══════════════════════════════════════════════════════════╝
echo.

:: Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found. Please install Python 3.8+
    pause
    exit /b 1
)

echo [1/5] Creating distribution folder...
if exist "dist" rmdir /s /q dist
mkdir dist
mkdir dist\WiseProfit

echo [2/5] Copying core files...
xcopy /E /I /Q src dist\WiseProfit\src >nul
xcopy /E /I /Q frontend\dist dist\WiseProfit\frontend\dist >nul
xcopy /E /I /Q user_strategies dist\WiseProfit\user_strategies >nul
copy api_server.py dist\WiseProfit\ >nul
copy requirements.txt dist\WiseProfit\ >nul
copy LAUNCH_WISEPROFIT.bat dist\WiseProfit\ >nul

echo [3/5] Creating .env template...
(
echo # WiseProfit Configuration
echo # ========================
echo.
echo # Exchange API ^(Get from Binance/KuCoin^)
echo API_KEY=your_api_key_here
echo API_SECRET=your_api_secret_here
echo EXCHANGE=binance
echo.
echo # Safety Settings
echo DRY_RUN=true
echo TESTNET=false
echo.
echo # Strategy Settings
echo STRATEGY_SMC=true
echo STRATEGY_ASTRO=false
echo STRATEGY_LIQUIDATION=true
echo WEIGHT_INSTITUTIONAL=2.0
) > dist\WiseProfit\.env.example

echo [4/5] Creating README...
(
echo # WiseProfit - Institutional Grade Crypto Trading Bot
echo.
echo ## Quick Start
echo.
echo 1. Rename `.env.example` to `.env`
echo 2. Add your exchange API keys to `.env`
echo 3. Double-click `LAUNCH_WISEPROFIT.bat`
echo 4. Open http://localhost:8080 in your browser
echo.
echo ## Features
echo - 100+ Trading Modules ^(SMC, Patterns, AI, Astrology^)
echo - Real-time Dashboard with Glassmorphism UI
echo - Plugin System for Custom Strategies
echo - Whale Alert Integration
echo - Institutional Data ^(Liquidations, Funding Rates^)
echo.
echo ## Requirements
echo - Python 3.8+
echo - Node.js 16+ ^(for development^)
echo.
echo ## Support
echo https://github.com/your-repo
) > dist\WiseProfit\README.md

echo [5/5] Creating ZIP archive...
powershell -Command "Compress-Archive -Path 'dist\WiseProfit\*' -DestinationPath 'dist\WiseProfit_v2.0.zip' -Force"

echo.
echo  ══════════════════════════════════════════════════════════════
echo   ✅ Package created successfully!
echo   📦 Location: dist\WiseProfit_v2.0.zip
echo  ══════════════════════════════════════════════════════════════
echo.

pause
