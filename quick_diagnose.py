"""Quick diagnostic for trading bot scores"""
from src.exchange_manager import ExchangeManager
from src.strategies.technical_indicators import TechnicalIndicators
from src.strategies.strategy_engine import StrategyEngine

ex = ExchangeManager()
ti = TechnicalIndicators
se = StrategyEngine()

# Get 4h trend
df_4h = ex.fetch_ohlcv('BTC/USDT', '4h', 100)
df_4h = ti.add_emas(df_4h)
curr_4h = df_4h.iloc[-1]

trend_bull = curr_4h['EMA_20'] > curr_4h['EMA_50']
trend_bear = curr_4h['EMA_20'] < curr_4h['EMA_50']

print("=" * 50)
print("MARKET CONDITIONS")
print("=" * 50)
print(f"4H Trend: {'BULLISH' if trend_bull else 'BEARISH' if trend_bear else 'NEUTRAL'}")
print(f"4H EMA_20: ${curr_4h['EMA_20']:.2f}")
print(f"4H EMA_50: ${curr_4h['EMA_50']:.2f}")

# Get 1h data and evaluate
df = ex.fetch_ohlcv('BTC/USDT', '1h', 100)
df = ti.add_all_indicators(df)
result = se.evaluate(df, trend_bull, trend_bear)

print("\n" + "=" * 50)
print("STRATEGY ENGINE RESULT")
print("=" * 50)
print(f"Signal: {result['signal']}")
print(f"Score Bull: {result['score_bullish']:.1f}")
print(f"Score Bear: {result['score_bearish']:.1f}")
print(f"Regime: {result['regime']}")

print("\n" + "=" * 50)
print("DIAGNOSIS")
print("=" * 50)

if trend_bear:
    print("⚠️ MARKET IS BEARISH - EMA_20 < EMA_50 on 4H")
    print("   This means:")
    print("   - Only SELL signals will score high")
    print("   - But SPOT trading CANNOT short sell!")
    print("   - Bot is correctly WAITING for bullish conditions")
    print("")
    print("💡 OPTIONS:")
    print("   1. Wait for market reversal (BTC needs to go up)")
    print("   2. Enable Futures mode if you have margin account")
    print("   3. Lower thresholds to catch small bounces (risky)")

if result['score_bearish'] > 0:
    print(f"\n📊 Bearish score is {result['score_bearish']:.1f}")
    print(f"   Reasons: {result['reasons_bearish']}")
    print("\n   But since you're in SPOT mode, SELL = can't trade")
