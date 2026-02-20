"""
WebSocket Manager
Handles real-time data streams from Binance via ThreadedWebsocketManager.
Provides instant price updates to replace slow REST polling.
"""
import time
import threading
from typing import Dict, Optional, Callable
from binance import ThreadedWebsocketManager
from src.config import API_KEY, SECRET_KEY

class WebSocketManager:
    """
    Manages real-time WebSocket connections for institutional-grade speed.
    """
    
    def __init__(self, exchange_id='binance'):
        self.exchange_id = exchange_id
        # Thread-safe price cache
        # Format: { 'BTC/USDT': { 'bid': 99000.0, 'ask': 99001.0, 'last': 99000.5, 'time': 123456789 } }
        self.prices = {} 
        self.lock = threading.Lock()
        self.running = False
        
        # Init Binance Threaded Manager
        # API keys are optional for public streams but good for rate limits
        self.twm = ThreadedWebsocketManager(api_key=API_KEY, api_secret=SECRET_KEY)
        self.streams = []
        
    def start(self):
        """
        Start the WebSocket manager thread.
        """
        if self.running:
            print("[WSS] Already running.")
            return

        print(f"[WSS] Starting WebSocket Manager for {self.exchange_id}...")
        self.twm.start()
        self.running = True
        
        # Default: Subscribe to all-ticker stream (heavy but comprehensive)
        # or just specific symbols. For now, let's do specific symbols to save bandwidth.
        # But for "Global" bot, maybe all markets? 
        # !ticker@arr is efficient for 1000+ pairs.
        
        print(f"[WSS] Subscribing to all market tickers (!ticker@arr)...")
        # specific for binance: !ticker@arr returns 24h rolling window stats for ALL symbols
        self.twm.start_ticker_socket(callback=self._handle_ticker_message)
        
    def stop(self):
        """
        Stop the WebSocket manager.
        """
        print("[WSS] Stopping...")
        self.twm.stop()
        self.running = False
        
    def subscribe_symbol(self, symbol: str):
        """
        Subscribe to a specific symbol's depth or trade stream.
        Note: !ticker@arr covers prices. This would be for order book.
        """
        # Clean symbol for Binance (BTC/USDT -> btcusdt)
        s = symbol.replace('/', '').lower()
        print(f"[WSS] Subscribing to Depth for {symbol}...")
        self.twm.start_depth_socket(callback=self._handle_depth_message, symbol=s)
        
    def get_price(self, symbol: str) -> Optional[float]:
        """
        Get latest price from cache. 0 latency.
        """
        # Normalize symbol: BTC/USDT -> BTCUSDT
        # The ticker stream returns symbols like 'BTCUSDT'
        std_symbol = symbol.replace('/', '').upper()
        
        with self.lock:
            data = self.prices.get(std_symbol)
            if data:
                return data.get('last')
        return None
        
    def get_ticker(self, symbol: str) -> Optional[Dict]:
        """
        Get full ticker (bid/ask) from cache.
        """
        std_symbol = symbol.replace('/', '').upper()
        with self.lock:
            return self.prices.get(std_symbol)

    def _handle_ticker_message(self, msg):
        """
        Callback for !ticker@arr stream.
        Msg is a list of tickers.
        """
        if not msg:
            return
            
        # If it's a list (all tickers)
        if isinstance(msg, list):
            with self.lock:
                timestamp = time.time()
                for t in msg:
                    # Binance format: s=Symbol, c=Last, b=Bid, a=Ask
                    symbol = t['s']
                    try:
                        self.prices[symbol] = {
                            'last': float(t['c']),
                            'bid': float(t['b']),
                            'ask': float(t['a']),
                            'time': timestamp
                        }
                    except:
                        pass
        # Single ticker
        elif isinstance(msg, dict) and 'e' in msg:
            pass # Handle error or specific event

    def _handle_depth_message(self, msg):
        """
        Callback for depth stream.
        """
        # Provide depth updates to OrderBookAnalyzer if needed
        pass
