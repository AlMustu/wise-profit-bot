import ccxt
import pandas as pd
import numpy as np
import time
from datetime import datetime
from src.bot import BotEngine
from src.config import TIMEFRAME, TRADING_PAIRS

class Backtester:
    def __init__(self, exchange_id='binance', symbol='BTC/USDT', days=30):
        self.bot = BotEngine(exchange_id)
        self.symbol = symbol
        self.days = days
        self.trades = []
        self.balance = 1000.0 # Virtual Balance
        self.initial_balance = 1000.0
        self.position = None # None or {'type': 'long', 'entry_price': X, 'size': Y, 'sl': A, 'tp': B}
        
    def fetch_history(self):
        """
        Fetch historical data for 1h and 4h.
        """
        print(f"Fetching {self.days} days of data for {self.symbol}...")
        
        # Calculate limit roughly
        # 1h: 24 * days
        limit_1h = 24 * self.days
        # But exchange limit is usually 1000. We might need logic to fetch more loops, 
        # but for V1 let's stick to max 1000 or whatever ccxt gives easily for 'since'.
        
        since = self.bot.exchange.exchange.milliseconds() - (self.days * 24 * 60 * 60 * 1000)
        
        # Fetch 1h
        # We'll use a simple loop to fetch full history if needed, but let's try a single large fetch if exchange supports
        # Binance supports 1000. 30 days * 24 = 720. So 1 call is enough for 30 days.
        # If days=90, we need more. Let's assume days=30 for now.
        
        all_candles_1h = self.bot.exchange.exchange.fetch_ohlcv(self.symbol, TIMEFRAME, limit=limit_1h)
        df_1h = pd.DataFrame(all_candles_1h, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
        
        # Fetch 4h
        limit_4h = int(limit_1h / 4) + 10 # Buffer
        all_candles_4h = self.bot.exchange.exchange.fetch_ohlcv(self.symbol, '4h', limit=limit_4h)
        df_4h = pd.DataFrame(all_candles_4h, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
        
        return df_1h, df_4h

    def run(self):
        df_1h_full, df_4h_full = self.fetch_history()
        
        if df_1h_full.empty:
            print("No data fetched.")
            return

        print(f"Running Backtest on {len(df_1h_full)} candles...")
        
        warmup = 100
        
        for i in range(warmup, len(df_1h_full)):
            # Current Candle (The one that just closed)
            candle = df_1h_full.iloc[i]
            
            # 1. Check Exits (SL/TP/Trailing) on current candle
            if self.position:
                self.check_exit(candle)
                
            # 2. If still no position, check Entry Signal
            if not self.position:
                # Prepare Slices
                start_idx = max(0, i - 500)
                current_slice_1h = df_1h_full.iloc[start_idx:i+1].copy() 
                
                curr_time = candle['timestamp']
                current_slice_4h = df_4h_full[df_4h_full['timestamp'] <= curr_time].tail(100).copy()
                
                if current_slice_4h.empty: continue

                # Analyze
                current_slice_4h = self.bot.ti.add_emas(current_slice_4h)
                trend_bullish = False
                trend_bearish = False
                if len(current_slice_4h) > 0:
                    curr_4h = current_slice_4h.iloc[-1]
                    # Check for valid EMA values (handle startup NaN)
                    if pd.notna(curr_4h['EMA_20']) and pd.notna(curr_4h['EMA_50']):
                        if curr_4h['EMA_20'] > curr_4h['EMA_50']:
                            trend_bullish = True
                        elif curr_4h['EMA_20'] < curr_4h['EMA_50']:
                             trend_bearish = True

                current_slice_1h = self.bot.ti.add_all_indicators(current_slice_1h)
                try:
                    current_slice_1h = self.bot.smc.analyze(current_slice_1h)
                except: continue
                
                signal, reason = self.bot.evaluate_signal(current_slice_1h, trend_bullish, trend_bearish)
                
                if signal == 'BUY':
                    self.open_position('long', candle['close'], candle['timestamp'], reason)
                # Shorting not implemented in bot fully yet, but supported here if needed
                # elif signal == 'SELL': self.open_position('short', ...)

        self.generate_report()

    def check_exit(self, candle):
        if self.position['type'] == 'long':
            # Check SL
            if candle['low'] <= self.position['sl']:
                self.close_position(self.position['sl'], candle['timestamp'], 'Stop Loss')
                return
            
            # Check TP
            if candle['high'] >= self.position['tp']:
                self.close_position(self.position['tp'], candle['timestamp'], 'Take Profit')
                return
                
            # Dynamic Trailing Logic (Simulated RiskManager)
            # If price moves up 1%, move SL up?
            from src.config import STOP_LOSS_PCT
            current_price = candle['close']
             
            # Update SL if price moves favorable
            # Simplified: Trailing SL logic from RiskManager
            # If Price > SL / (1-SL_PCT) * 1.05 ?? 
            # Simple simulation: Always keep SL at most 5% away if in profit
             
            target_sl = current_price * (1 - STOP_LOSS_PCT)
            if target_sl > self.position['sl']:
                 self.position['sl'] = target_sl # Trail it up

    def open_position(self, type, price, timestamp, reason):
        # SL/TP
        from src.config import STOP_LOSS_PCT, TAKE_PROFIT_PCT
        sl = price * (1 - STOP_LOSS_PCT)
        tp = price * (1 + TAKE_PROFIT_PCT)
        
        size = 50.0 # Fixed $50 risk
        if size > self.balance: size = self.balance
        
        self.position = {
            'type': type,
            'entry_price': price,
            'size_usd': size,
            'amount': size / price,
            'sl': sl,
            'tp': tp,
            'entry_time': timestamp,
            'reason': reason
        }
        self.balance -= size # Deduct from free margin (simple spot logic)
        
    def close_position(self, price, timestamp, reason):
        pos = self.position
        
        # Calculate PnL
        value = pos['amount'] * price
        pnl = value - pos['size_usd']
        
        self.balance += value # Return capital + pnl
        
        self.trades.append({
            'entry_time': pd.to_datetime(pos['entry_time'], unit='ms'),
            'exit_time': pd.to_datetime(timestamp, unit='ms'),
            'type': pos['type'],
            'entry_price': pos['entry_price'],
            'exit_price': price,
            'pnl': pnl,
            'reason': reason,
            'entry_reason': pos['reason']
        })
        
        self.position = None

    def generate_report(self):
        print("\n=== Backtest Report ===")
        print(f"Initial Balance: ${self.initial_balance:.2f}")
        print(f"Final Balance:   ${self.balance:.2f}")
        
        total_trades = len(self.trades)
        if total_trades == 0:
            print("No trades executed.")
            return
            
        wins = [t for t in self.trades if t['pnl'] > 0]
        losses = [t for t in self.trades if t['pnl'] <= 0]
        
        win_rate = (len(wins) / total_trades) * 100
        total_pnl = self.balance - self.initial_balance
        
        print(f"Total Trades:    {total_trades}")
        print(f"Win Rate:        {win_rate:.2f}%")
        print(f"Total PnL:       ${total_pnl:.2f}")
        print("\nRecent Trades:")
        for t in self.trades[-5:]:
             print(f"{t['entry_time']} -> {t['exit_time']} | {t['type'].upper()} | PnL: ${t['pnl']:.2f} ({t['reason']})")

if __name__ == '__main__':
    from src.config import TRADING_PAIRS
    
    print(f"Starting Multi-Pair Backtest on: {TRADING_PAIRS}")
    
    for pair in TRADING_PAIRS:
        print(f"\n{'='*40}")
        print(f"BACKTESTING: {pair}")
        print(f"{'='*40}")
        try:
            bt = Backtester(symbol=pair)
            bt.run()
        except Exception as e:
            print(f"Error testing {pair}: {e}")
            
    print("\nAll backtests complete.")
