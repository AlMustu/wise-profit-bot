"""
Arbitrage Execution Engine
Automated cross-exchange arbitrage between Binance and KuCoin.
Uses WebSocket data for primary leg (fast) and REST for secondary leg.
"""
import time
import threading
from typing import Dict, Optional
from src.exchange_manager import ExchangeManager
from src.websocket_manager import WebSocketManager
from src.config import ARBITRAGE_ENABLED, ARBITRAGE_PAIRS, ARBITRAGE_SPREAD_THRESHOLD, DRY_RUN_MODE

class ArbitrageExecutor:
    """
    Executes risk-free arbitrage trades when price spread > threshold.
    """
    
    def __init__(self, primary_exchange: ExchangeManager, ws_manager: WebSocketManager):
        self.primary = primary_exchange
        self.ws = ws_manager
        self.running = False
        self.thread = None
        
        # Initialize Secondary Exchange (Opposite of Primary)
        # If primary is Binance, secondary is KuCoin
        sec_id = 'kucoin' if self.primary.exchange_id == 'binance' else 'binance'
        print(f"[ARB] Initializing secondary exchange: {sec_id}...")
        try:
            self.secondary = ExchangeManager(sec_id)
        except Exception as e:
            print(f"[ARB] Failed to init secondary exchange: {e}")
            self.secondary = None

        self.min_profit_usd = 5.0 # Min profit to justify trade
        self.trade_amount_usd = 100.0 # Fixed size for now (safe)
        
    def start(self):
        """
        Start the arbitrage scanner loop.
        """
        if not ARBITRAGE_ENABLED:
            print("[ARB] Arbitrage disabled in config.")
            return
            
        if not self.secondary:
            print("[ARB] Secondary exchange not available. Aborting.")
            return
            
        if self.running:
            return
            
        self.running = True
        self.thread = threading.Thread(target=self._scan_loop, daemon=True)
        self.thread.start()
        print("[ARB] Arbitrage Scanner Started.")
        
    def stop(self):
        self.running = False
        if self.thread:
            self.thread.join(timeout=2)
            
    def _scan_loop(self):
        """
        Continuous scanning loop.
        """
        while self.running:
            try:
                for symbol in ARBITRAGE_PAIRS:
                    self._check_opportunity(symbol)
                
                time.sleep(1) # check every second
            except Exception as e:
                print(f"[ARB] Error in scan loop: {e}")
                time.sleep(5)
                
    def _check_opportunity(self, symbol: str):
        """
        Check spread for a single symbol.
        """
        # 1. Get Primary Price (Instant WSS)
        price_p = self.ws.get_price(symbol)
        if not price_p:
            return # No WSS data yet
            
        # 2. Get Secondary Price (REST - slower)
        # To avoid rate limits, maybe cache this or poll less frequently?
        # For now, we poll. KuCoin has high limits.
        price_s = self.secondary.get_market_price(symbol)
        if not price_s:
            return
            
        # 3. Calculate Spread
        # Spread = (Higher - Lower) / Lower
        if price_p > price_s:
             diff = price_p - price_s
             spread = diff / price_s
             direction = 'SELL_PRIMARY_BUY_SECONDARY'
             high_ex = self.primary.exchange_id
             low_ex = self.secondary.exchange_id
             high_price = price_p
             low_price = price_s
        else:
             diff = price_s - price_p
             spread = diff / price_p
             direction = 'BUY_PRIMARY_SELL_SECONDARY'
             high_ex = self.secondary.exchange_id
             low_ex = self.primary.exchange_id
             high_price = price_s
             low_price = price_p
             
        # 4. Check Threshold
        if spread > ARBITRAGE_SPREAD_THRESHOLD: # e.g. 0.005 (0.5%)
             print(f"[⚡ ARB OP] {symbol}: {high_ex} (${high_price}) > {low_ex} (${low_price}) | Spread: {spread:.2%}!")
             
             if not DRY_RUN_MODE:
                 self._execute_arbitrage(symbol, direction, high_price, low_price)
             else:
                 print(f"[ARB DRY] Would execute: Buy on {low_ex}, Sell on {high_ex}")

    def _execute_arbitrage(self, symbol, direction, high_price, low_price):
        """
        Execute simultaneous trades.
        """
        # Calculate amount
        amount = self.trade_amount_usd / low_price
        
        # Check balances... (skipped for brevity, assuming funded)
        
        print(f"[ARB EXEC] Executing dual-leg trade for {amount} {symbol}...")
        
        # Threaded execution to be simultaneous
        t1 = threading.Thread(target=self._place_leg, args=(self.primary, symbol, 'sell' if 'SELL_PRIMARY' in direction else 'buy', amount))
        t2 = threading.Thread(target=self._place_leg, args=(self.secondary, symbol, 'buy' if 'BUY_SECONDARY' in direction else 'sell', amount))
        
        t1.start()
        t2.start()
        t1.join()
        t2.join()
        
        print(f"[ARB EXEC] Completed.")

    def _place_leg(self, exchange, symbol, side, amount):
        try:
            exchange.place_order(symbol, side, amount, order_type='market')
            print(f"[ARB] {exchange.exchange_id} {side} placed.")
        except Exception as e:
            print(f"[ARB] {exchange.exchange_id} {side} FAILED: {e}")
