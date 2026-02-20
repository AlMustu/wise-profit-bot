"""
Backtesting Launcher
Run with: python run_backtest.py --symbol BTC/USDT --days 30 --timeframe 1h
         python run_backtest.py --demo  (offline demo with sample data)
"""
import sys
import os
import argparse
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from src.advanced_backtester import AdvancedBacktester

def generate_demo_data(days=30):
    """Generate realistic BTC price data for demo purposes."""
    candles = days * 24  # 1h candles
    
    # Simulate realistic price movement
    np.random.seed(42)  # Reproducible
    base_price = 90000
    returns = np.random.normal(0.0002, 0.01, candles)  # Slight uptrend with volatility
    
    prices = [base_price]
    for r in returns:
        prices.append(prices[-1] * (1 + r))
    
    # Build OHLCV
    data = []
    start_time = datetime.now() - timedelta(days=days)
    
    for i in range(candles):
        t = start_time + timedelta(hours=i)
        close = prices[i+1]
        open_ = prices[i]
        high = max(open_, close) * (1 + np.random.uniform(0, 0.005))
        low = min(open_, close) * (1 - np.random.uniform(0, 0.005))
        volume = np.random.uniform(100, 500) * close / 90000
        
        data.append({
            'timestamp': t,
            'open': open_,
            'high': high,
            'low': low,
            'close': close,
            'volume': volume
        })
    
    return pd.DataFrame(data)

def main():
    parser = argparse.ArgumentParser(description='Run Advanced Backtest')
    parser.add_argument('--symbol', type=str, default='BTC/USDT', help='Trading Pair (e.g. BTC/USDT)')
    parser.add_argument('--days', type=int, default=30, help='Days of history to test')
    parser.add_argument('--timeframe', type=str, default='1h', help='Timeframe (1h, 4h, 1d)')
    parser.add_argument('--optimize', action='store_true', help='Run optimization grid search')
    parser.add_argument('--demo', action='store_true', help='Use demo data (offline mode)')
    
    args = parser.parse_args()
    
    print(f"🚀 Starting Backtest for {args.symbol} ({args.days} days, {args.timeframe})...")
    
    try:
        bt = AdvancedBacktester()
        
        if args.demo:
            print("📊 Demo Mode: Using generated sample data...")
            df = generate_demo_data(args.days)
            df = bt.add_indicators(df)
            df = bt.generate_signals(df)
            results = bt.simulate(df)
            
            if 'error' in results:
                print(f"❌ Error: {results['error']}")
            else:
                print("\n📊 Demo Backtest Results:")
                print(f"   Total Trades: {results['total_trades']}")
                print(f"   Win Rate: {results['win_rate']:.1f}%")
                print(f"   Total PnL: ${results['total_pnl']}")
                print(f"   Return: {results['total_return_pct']}%")
                print(f"   Sharpe Ratio: {results['sharpe_ratio']}")
                print(f"   Max Drawdown: {results['max_drawdown_pct']}%")
                print("\n✅ Demo complete. Use without --demo for live data.")
        
        elif args.optimize:
            print("🔬 Running Parameter Optimization...")
            results = bt.optimize_parameters(args.symbol, args.timeframe, args.days)
            best = results.get('best')
            if best:
                print("\n✅ Best Parameters Found:")
                print(f"   Shape Ratio: {best.get('sharpe', 0):.2f}")
                print(f"   Return: {best.get('total_return', 0):.2f}%")
                print(f"   Win Rate: {best.get('win_rate', 0):.1f}%")
                print(f"   Config: SL={best['stop_loss']}, TP={best['take_profit']}, Threshold={best['threshold']}")
            else:
                print("❌ Optimization failed to find profitable parameters.")
        else:
            # Standard Backtest
            results = bt.run_full_backtest(args.symbol, args.timeframe, args.days)
            
            if 'error' in results:
                print(f"❌ Error: {results['error']}")
            else:
                print("\n📊 Backtest Results:")
                print(f"   Total Trades: {results['total_trades']}")
                print(f"   Win Rate: {results['win_rate']:.1f}%")
                print(f"   Total PnL: ${results['total_pnl']}")
                print(f"   Return: {results['total_return_pct']}%")
                print(f"   Sharpe Ratio: {results['sharpe_ratio']}")
                print(f"   Max Drawdown: {results['max_drawdown_pct']}%")
                
    except Exception as e:
        print(f"❌ Fatal Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

