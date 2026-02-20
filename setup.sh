#!/bin/bash
echo "=================================================="
echo "  Crypto Trading Bot - Institutional Setup (Unix)"
echo "=================================================="
echo

# Check for Python
if ! command -v python3 &> /dev/null
then
    echo "[ERROR] Python 3 not found! Please install Python 3.9+"
    exit
fi

# Create Virtual Environment
echo "[1/3] Creating virtual environment (.venv)..."
python3 -m venv .venv

# Activate .venv and install dependencies
echo "[2/3] Installing dependencies from requirements.txt..."
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# Initialize .env if missing
if [ ! -f .env ]; then
    echo "[3/3] Creating initial .env template..."
    echo "API_KEY=your_key_here" > .env
    echo "SECRET_KEY=your_secret_here" >> .env
    echo "TELEGRAM_BOT_TOKEN=" >> .env
    echo "TELEGRAM_CHAT_ID=" >> .env
    echo "TIMEFRAME=5m" >> .env
    echo "RISK_PER_TRADE=50" >> .env
else
    echo "[3/3] .env already exists, skipping template creation."
fi

echo
echo "=================================================="
echo "  SETUP COMPLETE!"
echo "=================================================="
echo
echo "To start the bot:"
echo "1. source .venv/bin/activate"
echo "2. python main.py"
echo
echo "To start the Dashboard:"
echo "1. streamlit run app.py"
echo
