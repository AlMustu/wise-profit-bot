# WISE PROFIT - Troubleshooting Guide

## 🔧 Quick Fixes

### ❌ "Module not found" Error
```bash
pip install -r requirements.txt
```

### ❌ "npm not recognized"
1. Install Node.js from https://nodejs.org
2. Restart your terminal
3. Run `SETUP.bat` again

### ❌ Dashboard Won't Start
```bash
cd frontend
npm install
```

### ❌ Port Already in Use
- Close all terminal windows
- Or restart your computer
- Then try again

---

## 🔍 Common Issues

### 1. Python Issues

| Error | Solution |
|-------|----------|
| `python not found` | Install from python.org, check "Add to PATH" |
| `pip not found` | Run `python -m pip install --upgrade pip` |
| `ModuleNotFoundError` | Run `pip install -r requirements.txt` |

### 2. Node.js Issues

| Error | Solution |
|-------|----------|
| `npm not recognized` | Install Node.js, restart terminal |
| `EACCES permission` | Run terminal as Administrator |
| `node_modules missing` | Run `npm install` in frontend folder |

### 3. API/Trading Issues

| Error | Solution |
|-------|----------|
| `Invalid API Key` | Check key in API Settings page |
| `Insufficient balance` | Add funds or enable Dry Run mode |
| `Rate limit exceeded` | Wait 1 minute, bot auto-recovers |
| `Connection timeout` | Check internet connection |

### 4. Dashboard Issues

| Error | Solution |
|-------|----------|
| Blank page | Clear browser cache, refresh |
| Page crashes | Check API server is running (port 5000) |
| Charts not loading | Refresh page, wait for data |

---

## 🛠️ Reset Everything

If nothing works, do a full reset:

```bash
# 1. Delete installed packages
rmdir /s /q frontend\node_modules

# 2. Delete Python cache
rmdir /s /q __pycache__
rmdir /s /q src\__pycache__

# 3. Reinstall everything
SETUP.bat
```

---

## 📞 Diagnostic Tool

Run `TROUBLESHOOT.bat` to automatically check:
- Python installation
- Node.js installation
- Required packages
- Port availability
- Configuration files

---

## 🔄 Bot Crashes & Auto-Recovery

The bot has a **Watchdog** system that automatically restarts if it crashes:

- `watchdog.py` monitors the main bot
- Auto-restarts within 5 seconds of crash
- Logs all crashes to `logs/` folder

To enable 24/7 operation:
```bash
python watchdog.py
```

---

## 📊 Check Logs

Logs are stored in:
```
logs/
├── bot.log       ← Main bot activity
├── trades.log    ← Trade execution
└── errors.log    ← Error messages
```

View recent errors:
```bash
type logs\errors.log
```
