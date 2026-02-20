# 🚀 WISE PROFIT - Quick Start Guide

## One-Click Launch

Double-click **LAUNCH_WISEPROFIT.bat** to start everything!

This will automatically:
1. Check Python and Node.js are installed
2. Install dependencies (first run only)
3. Start the API server (port 5000)
4. Start the Bot Engine (with auto-restart)
5. Start the Dashboard (port 3000)
6. Open your browser to http://localhost:3000

---

## Manual Launch (Alternative)

If you prefer to start components separately:

### 1. Start API Server
```bash
python api_server.py
```
Runs on: http://localhost:5000

### 2. Start Bot Engine
```bash
python watchdog.py
```
Runs the trading bot with auto-restart on crash.

### 3. Start Frontend Dashboard
```bash
cd frontend
npm run dev
```
Opens on: http://localhost:3000

---

## First Time Setup

1. Copy `.env.example` to `.env`
2. Add your API keys:
   - `API_KEY` = Your Binance API Key
   - `SECRET_KEY` = Your Binance Secret Key
3. Configure trading pairs in `.env`
4. Run `LAUNCH_WISEPROFIT.bat`

---

## Project Structure

```
Crypto Trading Bot/
├── LAUNCH_WISEPROFIT.bat   # 🚀 Main launcher (click this!)
├── api_server.py           # Flask API backend
├── watchdog.py             # Bot auto-restart daemon
├── run_backtest.py         # Strategy backtesting
├── frontend/               # React dashboard
│   ├── src/
│   │   ├── pages/         # Dashboard, TradeFeed, AIBrain, etc.
│   │   ├── components/    # Sidebar, TradeCard, etc.
│   │   └── index.css      # Premium theme
│   └── dist/              # Built production files
├── src/                    # Bot core modules (111 total)
│   ├── bot.py             # Main trading engine
│   ├── strategies/        # Trading strategies
│   ├── trailing_manager.py # Smart trailing stops
│   ├── position_sizer.py  # Dynamic position sizing
│   ├── sniper_entry.py    # Optimal entry scoring
│   └── ...                # 100+ more modules
├── tests/                  # Test suite
└── user_strategies/        # Custom strategy plugins
```

---

## Troubleshooting

Run `TROUBLESHOOT.bat` for diagnostics.

Common issues:
- **Port in use**: Close other apps using ports 3000 or 5000
- **API errors**: Check your `.env` file for valid keys
- **No trades**: Ensure `DRY_RUN_MODE=True` for paper trading

---

## Support

See `TROUBLESHOOTING.md` for detailed help.

Happy Trading! 💰
