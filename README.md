# WISE PROFIT - Portable Trading Bot

## 📦 Moving to Another Device

### Step 1: Copy to USB
Copy the entire `Crypto Trading bot` folder to your USB drive.

### Step 2: On the New Device
1. Plug in USB
2. Copy folder to the new computer
3. Run `SETUP.bat` (first time only)
4. Run `START_WISEPROFIT.bat`

### Requirements (Auto-detected by SETUP.bat)
- Windows 10/11
- Python 3.10+ (https://python.org)
- Node.js 18+ (https://nodejs.org)

---

## 🚀 Quick Start

| Script | Purpose |
|--------|---------|
| `SETUP.bat` | First-time setup (installs dependencies) |
| `START_WISEPROFIT.bat` | Start the dashboard |
| `START_BOT.bat` | Start autonomous trading |

---

## ⚙️ Configuration

1. Open dashboard: http://localhost:3000
2. Go to **API Settings**
3. Enter your exchange API keys
4. Toggle Dry Run OFF only when ready for real trading

---

## 📁 What's Included

```
Crypto Trading bot/
├── SETUP.bat              ← Run first on new device
├── START_WISEPROFIT.bat   ← Start dashboard
├── START_BOT.bat          ← Start trading bot
├── api_server.py          ← Backend API
├── watchdog.py            ← 24/7 bot runner
├── src/                   ← 100 trading modules
└── frontend/              ← React dashboard
```
