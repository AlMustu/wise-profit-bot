# Diagnostic script to check why scores are 0
from src.exchange_manager import ExchangeManager
from src.strategies.technical_indicators import TechnicalIndicators
from src.strategies.strategy_engine import StrategyEngine

# Initialize
ex = ExchangeManager()
ti = TechnicalIndicators
se = StrategyEngine()

# Fetch BTC data
print("Fetching BTC/USDT 1h data...")
df = ex.fetch_ohlcv('BTC/USDT', '1h', 100)
print(f"Raw OHLCV rows: {len(df)}")

# Add indicators
df = ti.add_all_indicators(df)
print(f"\nColumns after add_all_indicators: {len(df.columns)}")

# Check key columns
curr = df.iloc[-1]
print(f"\n--- Key Indicator Values (Last Candle) ---")
print(f"EMA_20: {curr.get('EMA_20', 'MISSING')}")
print(f"EMA_50: {curr.get('EMA_50', 'MISSING')}")
print(f"RSI: {curr.get('RSI', 'MISSING')}")
print(f"ADX: {curr.get('ADX', 'MISSING')}")
print(f"BOS_Bullish: {curr.get('BOS_Bullish', 'MISSING')}")
print(f"BOS_Bearish: {curr.get('BOS_Bearish', 'MISSING')}")

# Check trend
ema_bullish = curr.get('EMA_20', 0) > curr.get('EMA_50', 0)
print(f"\nEMA_20 > EMA_50 (Bullish): {ema_bullish}")

# Simulate higher TF check
print("\nFetching 4h data for trend check...")
df_htf = ex.fetch_ohlcv('BTC/USDT', '4h', 100)
df_htf = ti.add_emas(df_htf)
curr_htf = df_htf.iloc[-1]
trend_bullish_4h = curr_htf['EMA_20'] > curr_htf['EMA_50']
trend_bearish_4h = curr_htf['EMA_20'] < curr_htf['EMA_50']
print(f"4H Trend Bullish: {trend_bullish_4h}")
print(f"4H Trend Bearish: {trend_bearish_4h}")

# Run strategy engine
print("\n--- Running Strategy Engine ---")
result = se.evaluate(df, trend_bullish_4h, trend_bearish_4h)
print(f"Signal: {result['signal']}")
print(f"Score Bullish: {result['score_bullish']}")
print(f"Score Bearish: {result['score_bearish']}")
print(f"Reasons Bullish: {result['reasons_bullish']}")
print(f"Reasons Bearish: {result['reasons_bearish']}")
print(f"Regime: {result['regime']}")
print(f"Debug: {result['debug']}")
