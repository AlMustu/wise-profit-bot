import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def get_env(key, default, cast_type=str):
    val = os.getenv(key, default)
    try:
        if cast_type == bool:
            return val.lower() in ('true', '1', 'yes')
        return cast_type(val)
    except:
        return default

# Supported Exchanges
EXCHANGES = ['binance', 'kucoin']
EXCHANGE_ID = get_env('EXCHANGE_ID', 'binance')

# API Credentials
# We check for both generic and exchange-specific keys for maximum compatibility
API_KEY = os.getenv('BINANCE_API_KEY', os.getenv('API_KEY', ''))
SECRET_KEY = os.getenv('BINANCE_API_SECRET', os.getenv('SECRET_KEY', ''))

# Default Trading Pairs (USDT)
# Can be loaded from .env as a comma-separated list
# Example: TRADING_PAIRS=BTC/USDT,ETH/USDT,SOL/USDT
env_pairs = get_env('TRADING_PAIRS', None)
if env_pairs:
    TRADING_PAIRS = [pair.strip() for pair in env_pairs.split(',')]
else:
    TRADING_PAIRS = [
        'BTC/USDT',
        'ETH/USDT',
        'SOL/USDT',
        'BNB/USDT',
        'XRP/USDT'
    ]

# Timeframes
TIMEFRAME = get_env('TIMEFRAME', '1h')
AUTO_SCAN_TOP_SYMBOLS = get_env('AUTO_SCAN_TOP_SYMBOLS', True, bool) # Auto-fetch top 200 pairs
SCAN_LIMIT = get_env('SCAN_LIMIT', 200, int)
SCAN_MIN_PRICE = get_env('SCAN_MIN_PRICE', 0.0, float) # e.g. 0.01 for > 1 cent
SCAN_MAX_PRICE = get_env('SCAN_MAX_PRICE', 1000000.0, float) # e.g. 1.0 for < $1
QUOTE_CURRENCY = get_env('QUOTE_CURRENCY', 'USDT') # Quote currency for pairs (USDT, BTC, USDC, BUSD, etc.)

# Risk Management
STOP_LOSS_PCT = get_env('STOP_LOSS_PCT', 0.05, float)
TAKE_PROFIT_PCT = get_env('TAKE_PROFIT_PCT', 0.10, float)
RISK_PER_TRADE = get_env('RISK_PER_TRADE', 50.0, float)
SIGNAL_THRESHOLD = get_env('SIGNAL_THRESHOLD', 4.0, float)  # Min score to execute trade (2.0-6.0)
PAPER_BALANCE = get_env('PAPER_BALANCE', 1000.0, float)  # Simulated balance for paper trading ($)

# --- Order Book Logic ---
ORDER_BOOK_DEPTH = get_env('ORDER_BOOK_DEPTH', 50, int)
WALL_THRESHOLD = get_env('WALL_THRESHOLD', 3.0, float)
IMBALANCE_THRESHOLD = get_env('IMBALANCE_THRESHOLD', 0.6, float)

# --- WebSocket & Arbitrage ---
USE_WEBSOCKETS = get_env('USE_WEBSOCKETS', True, bool)  # Real-time data
ARBITRAGE_ENABLED = get_env('ARBITRAGE_ENABLED', False, bool)
ARBITRAGE_SPREAD_THRESHOLD = get_env('ARBITRAGE_SPREAD_THRESHOLD', 0.5, float)  # 0.5% for exec
ARBITRAGE_PAIRS = ['BTC/USDT', 'ETH/USDT', 'SOL/USDT', 'BNB/USDT']  # High liquidity only

# --- AI Consensus Engine (God Mode) ---
AI_CONSENSUS_ENABLED = get_env('AI_CONSENSUS_ENABLED', True, bool)
ai_w = get_env('AI_WEIGHT', 0.3, float)
whale_w = get_env('WHALE_WEIGHT', 0.2, float)
sent_w = get_env('SENTIMENT_WEIGHT', 0.1, float)
tech_w = get_env('TECHNICAL_WEIGHT', 0.4, float)

# Normalize weights to ensure sum = 1.0
total_w = ai_w + whale_w + sent_w + tech_w
AI_WEIGHT = ai_w / total_w
WHALE_WEIGHT = whale_w / total_w
SENTIMENT_WEIGHT = sent_w / total_w
TECHNICAL_WEIGHT = tech_w / total_w

CONSENSUS_THRESHOLD = get_env('CONSENSUS_THRESHOLD', 65, int)  # Min score / 100

# Strategy Toggles (Feature Flags)
STRATEGY_MTF_FILTER = get_env('STRATEGY_MTF_FILTER', True, bool) # 4H Trend - Re-enabled for quality
STRATEGY_KILL_ZONES = get_env('STRATEGY_KILL_ZONES', False, bool) # Time Filter (Disabled for 24/7)
STRATEGY_SMC = get_env('STRATEGY_SMC', True, bool) # Smart Money (OB, Fibs, BOS)
STRATEGY_PATTERNS = get_env('STRATEGY_PATTERNS', True, bool) # Chart & Candlestick Patterns
STRATEGY_VOLUME = get_env('STRATEGY_VOLUME', True, bool) # Volume Spikes
STRATEGY_SNR = get_env('STRATEGY_SNR', True, bool) # Support & Resistance
STRATEGY_RSI = get_env('STRATEGY_RSI', True, bool) # RSI Momentum
STRATEGY_SENTIMENT = get_env('STRATEGY_SENTIMENT', True, bool) # AI News Sentiment
STRATEGY_GLOBAL_24H = get_env('STRATEGY_GLOBAL_24H', True, bool) # If True, ignores Kill Zones
STRATEGY_DIVERGENCE = get_env('STRATEGY_DIVERGENCE', True, bool) # RSI Hidden Divergence
STRATEGY_HARMONICS = get_env('STRATEGY_HARMONICS', True, bool) # ABCD Patterns
STRATEGY_LINREG = get_env('STRATEGY_LINREG', True, bool) # Regression Channels
STRATEGY_VOL_PROFILE = get_env('STRATEGY_VOL_PROFILE', True, bool) # Volume POC
STRATEGY_ASTRO = get_env('STRATEGY_ASTRO', True, bool) # Financial Astrology
STRATEGY_LIQUIDATION = get_env('STRATEGY_LIQUIDATION', True, bool) # Liquidation Maps (Short Squeeze)
STRATEGY_FUNDING = get_env('STRATEGY_FUNDING', True, bool) # Funding Rates & OI

# ==============================================================================
# TRADING MODES
# ==============================================================================
ACTIVE_MODE = "Day Trading" # Default


TRADING_MODES = {
    "Ultra Scalping": {
        "TIMEFRAME": "1m",
        "TREND_TIMEFRAME": "15m",
        "RISK_PER_TRADE": 5.0,  # Small size for quick trades
        "STOP_LOSS_PCT": 0.005, # 0.5% - Very tight stop (fallback if ATR unavailable)
        "TAKE_PROFIT_PCT": 0.015, # 1.5% - 3:1 R:R
        "ATR_SL_MULT": 1.0,     # ATR multiplier for stop loss
        "ATR_TP_MULT": 3.0,     # ATR multiplier for take profit (3:1 R:R)
        "DCA_ENABLED": False,
        "SCAN_INTERVAL": 15,  # Scan every 15 seconds
        "DESCRIPTION": "1-minute bars, ultra-fast trades, tight stops."
    },
    "Scalping": {
        "TIMEFRAME": "5m",
        "TREND_TIMEFRAME": "1h",
        "RISK_PER_TRADE": 10.0,
        "STOP_LOSS_PCT": 0.01,  # 1% stop (fallback)
        "TAKE_PROFIT_PCT": 0.03, # 3% target - 3:1 R:R
        "ATR_SL_MULT": 1.2,
        "ATR_TP_MULT": 3.6,     # 3:1 R:R
        "DCA_ENABLED": False,
        "SCAN_INTERVAL": 30,  # Scan every 30 seconds
        "DESCRIPTION": "5-minute bars, fast trades, tight stops."
    },
    "Day Trading": {
        "TIMEFRAME": "1h",
        "TREND_TIMEFRAME": "4h",
        "RISK_PER_TRADE": 25.0,
        "STOP_LOSS_PCT": 0.03,  # 3% (fallback)
        "TAKE_PROFIT_PCT": 0.09, # 9% - 3:1 R:R
        "ATR_SL_MULT": 1.5,
        "ATR_TP_MULT": 4.5,     # 3:1 R:R
        "DCA_ENABLED": True,
        "SCAN_INTERVAL": 60,  # Scan every minute
        "DESCRIPTION": "Intraday trends, balanced risk."
    },
    "Swing": {
        "TIMEFRAME": "4h",
        "TREND_TIMEFRAME": "1d",
        "RISK_PER_TRADE": 50.0,
        "STOP_LOSS_PCT": 0.06,  # 6% (fallback)
        "TAKE_PROFIT_PCT": 0.18, # 18% - 3:1 R:R
        "ATR_SL_MULT": 2.0,
        "ATR_TP_MULT": 6.0,     # 3:1 R:R
        "DCA_ENABLED": True,
        "SCAN_INTERVAL": 300,  # Scan every 5 minutes
        "DESCRIPTION": "Multi-day moves, wider stops."
    },
    "Investing": {
        "TIMEFRAME": "1d",
        "TREND_TIMEFRAME": "1w",
        "RISK_PER_TRADE": 100.0,
        "STOP_LOSS_PCT": 0.10,  # 10% (fallback)
        "TAKE_PROFIT_PCT": 0.40, # 40% - 4:1 R:R
        "ATR_SL_MULT": 2.5,
        "ATR_TP_MULT": 10.0,    # 4:1 R:R
        "DCA_ENABLED": True,
        "SCAN_INTERVAL": 600,  # Scan every 10 minutes
        "DESCRIPTION": "Long term accumulation, very wide stops."
    }
}

# Apply Default Mode Settings (Initial Load)
_mode = TRADING_MODES[ACTIVE_MODE]
# If TIMEFRAME was not set by env, verify key exists
if 'TIMEFRAME' not in locals():
    TIMEFRAME = _mode["TIMEFRAME"]
# Note: Variables like TIMEFRAME are already defined above by get_env, but defaults might differ.
# To allow Modes to override, we should re-assign if needed, or rely on env.
# For now, let's keep the dict definition so api_server can import it.

# --- Strategy Weights (The "No-Code" Tuning System) ---
# ============ FIX 31: DATA-DRIVEN WEIGHT REBALANCE ============
WEIGHT_EMA = get_env('WEIGHT_EMA', 1.5, float)              # Primary trend signal (was 1.0)
WEIGHT_RSI_LEVEL = get_env('WEIGHT_RSI_LEVEL', 0.8, float)  # Secondary momentum (was 1.0)
WEIGHT_HIDDEN_DIV = get_env('WEIGHT_HIDDEN_DIV', 1.5, float) # Divergences weaker in trends (was 2.0)
WEIGHT_SMC_BOS = get_env('WEIGHT_SMC_BOS', 2.0, float)      # Core ICT signal (was 1.5)
WEIGHT_SMC_FVG = get_env('WEIGHT_SMC_FVG', 1.5, float)
WEIGHT_SMC_OB = get_env('WEIGHT_SMC_OB', 2.0, float)
WEIGHT_PATTERN_CDL = get_env('WEIGHT_PATTERN_CDL', 1.5, float) # Engulfing is high-value (was 1.0)
WEIGHT_PATTERN_CHART = get_env('WEIGHT_PATTERN_CHART', 2.0, float)
WEIGHT_SNR = get_env('WEIGHT_SNR', 1.0, float)
WEIGHT_LIQUIDITY_SWEEP = get_env('WEIGHT_LIQUIDITY_SWEEP', 2.5, float) # ICT Power Move
WEIGHT_HARMONIC = get_env('WEIGHT_HARMONIC', 2.0, float)
WEIGHT_LINREG = get_env('WEIGHT_LINREG', 1.5, float)
WEIGHT_VOL_POC = get_env('WEIGHT_VOL_POC', 1.0, float)
WEIGHT_ASTRO = get_env('WEIGHT_ASTRO', 0.1, float)          # Near-zero alpha (was 0.5)
WEIGHT_INSTITUTIONAL = get_env('WEIGHT_INSTITUTIONAL', 2.0, float) # Liquidation/Funding

# --- Sniper Mode Settings ---
MIN_CONFLUENCE = get_env('MIN_CONFLUENCE', 2, int) # Min number of distinct confirmation types needed (Trend, Momentum, Structure, Volume)

ASIAN_SESSION_START = 0  # 00:00 UTC
ASIAN_SESSION_END = 8    # 08:00 UTC

ENABLE_TELEGRAM = get_env('ENABLE_TELEGRAM', False, bool) # Notification Toggle

# API Keys
CRYPTOPANIC_API_KEY = get_env('CRYPTOPANIC_API_KEY', '')
CRYPTOPANIC_PLAN = get_env('CRYPTOPANIC_PLAN', 'developer')
TELEGRAM_BOT_TOKEN = get_env('TELEGRAM_BOT_TOKEN', '')
TELEGRAM_CHAT_ID = get_env('TELEGRAM_CHAT_ID', '')

# Bot Settings
CANDLE_LIMIT = get_env('CANDLE_LIMIT', 500, int)
DRY_RUN_MODE = get_env('DRY_RUN_MODE', True, bool)
LOG_LEVEL = get_env('LOG_LEVEL', 'INFO')

# --- Scalping Settings ---
SCALP_TIMEFRAME = get_env('SCALP_TIMEFRAME', '5m')  # Fast timeframe for entries
TREND_TIMEFRAME = get_env('TREND_TIMEFRAME', '1h')  # Higher TF for trend context
MAX_HOLD_MINUTES = get_env('MAX_HOLD_MINUTES', 60, int)  # Max hold time for profitable exits

# --- Smart DCA Settings ---
DCA_DROP_PCT = get_env('DCA_DROP_PCT', 0.10, float)  # 10% drop required for DCA
MAX_DCA_POSITIONS = get_env('MAX_DCA_POSITIONS', 5, int)  # Max 5 buys per symbol

# --- ATR-Based Dynamic Stops ---
USE_ATR_STOPS = get_env('USE_ATR_STOPS', True, bool)  # Use ATR-based dynamic SL/TP

# --- Portfolio Risk Controls ---
MAX_DAILY_LOSS_PCT = get_env('MAX_DAILY_LOSS_PCT', 0.05, float)  # 5% daily loss circuit breaker
MAX_PORTFOLIO_EXPOSURE = get_env('MAX_PORTFOLIO_EXPOSURE', 0.80, float)  # Max 80% of balance deployed
MAX_CORRELATED_POSITIONS = get_env('MAX_CORRELATED_POSITIONS', 3, int)  # Max correlated open positions

# --- ML Auto-Retrain ---
ML_AUTO_RETRAIN_TRADES = get_env('ML_AUTO_RETRAIN_TRADES', 100, int)  # Auto-retrain every N trades
ML_AUTO_RETRAIN_DAYS = get_env('ML_AUTO_RETRAIN_DAYS', 7, int)  # Or every N days

# --- SUPREME MODE (Tier 4 / God Tier) ---
ENABLE_DEX_SNIPER = get_env('ENABLE_DEX_SNIPER', True, bool) # Detect new pairs
ENABLE_WHALE_COPY = get_env('ENABLE_WHALE_COPY', True, bool) # Copy top wallets
ENABLE_PARTIAL_TP = get_env('ENABLE_PARTIAL_TP', True, bool) # 3-Level Take Profit
ENABLE_WIN_STREAK_SCALING = get_env('ENABLE_WIN_STREAK_SCALING', True, bool) # Scale size on wins

