"""
WebSocket Manager
Handles real-time data streams from CCXT Pro for universal exchange support.
Provides instant price updates and Level 2 Order Books to replace slow REST polling.
"""
import time
import threading
import asyncio
from typing import Dict, Optional, Callable
import ccxt.pro as ccxtpro
from src.config import API_KEY, SECRET_KEY

class WebSocketManager:
    """
    Manages real-time WebSocket connections for institutional-grade speed across 100+ exchanges.
    """
    
    def __init__(self, exchange_id='binance'):
        self.exchange_id = exchange_id
        # Thread-safe price cache
        # Format: { 'BTC/USDT': { 'bid': 99000.0, 'ask': 99001.0, 'last': 99000.5, 'time': 123456789 } }
        self.prices = {} 
        self.orderbooks = {}
        self.lock = threading.Lock()
        self.running = False
        
        # We will initialize the exchange instance inside the async thread
        self.exchange = None
        self.loop = None
        self.thread = None
        
        # Subscribed symbols
        self.subscribed_price_symbols = set()
        self.subscribed_depth_symbols = set()
        self._price_task = None
        self._depth_tasks = {}
        
    def start(self):
        """
        Start the WebSocket manager thread and asyncio loop.
        """
        if self.running:
            print("[WSS] Already running.")
            return

        print(f"[WSS] Starting Universal WebSocket Manager for {self.exchange_id}...")
        self.running = True
        self.loop = asyncio.new_event_loop()
        self.thread = threading.Thread(target=self._start_loop, args=(self.loop,), daemon=True)
        self.thread.start()
        
    def _start_loop(self, loop):
        asyncio.set_event_loop(loop)
        # Initialize exchange within the loop
        exchange_class = getattr(ccxtpro, self.exchange_id)
        self.exchange = exchange_class({
            'enableRateLimit': True,
        })
        # Keep loop alive
        loop.run_forever()

    def stop(self):
        """
        Stop the WebSocket manager and close connections.
        """
        print("[WSS] Stopping...")
        self.running = False
        if self.loop and self.exchange:
            asyncio.run_coroutine_threadsafe(self.exchange.close(), self.loop)
        if self.loop:
            self.loop.call_soon_threadsafe(self.loop.stop)
        
    def subscribe_symbol(self, symbol: str):
        """
        Subscribe to a specific symbol's depth or trade stream.
        """
        # Standardize symbol (e.g., BTC/USDT)
        std_symbol = symbol.upper()
        
        if std_symbol not in self.subscribed_depth_symbols:
            self.subscribed_depth_symbols.add(std_symbol)
            print(f"[WSS] Subscribing to Depth and Tickers for {std_symbol}...")
            if self.loop:
                asyncio.run_coroutine_threadsafe(self._watch_ticker_loop(std_symbol), self.loop)
                asyncio.run_coroutine_threadsafe(self._watch_order_book_loop(std_symbol), self.loop)
        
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

    def get_orderbook(self, symbol: str) -> Optional[Dict]:
        """
        Get latest L2 order book (bids/asks).
        """
        std_symbol = symbol.replace('/', '').upper()
        if '/' not in std_symbol and len(std_symbol) > 3:
             # Just a fallback normalizer if they passed BTCUSDT
             std_symbol = symbol.upper()
             
        # Fallback normalizer
        if std_symbol not in self.orderbooks and '/' not in symbol:
            symbol_formatted = f"{symbol[:-4]}/{symbol[-4:]}" if symbol.endswith('USDT') else symbol
            std_symbol = symbol_formatted.upper()
            
        with self.lock:
            return self.orderbooks.get(std_symbol)

    async def _watch_ticker_loop(self, symbol):
        """Continuous async loop to fetch ccxt.pro tickers"""
        while self.running:
            try:
                ticker = await self.exchange.watch_ticker(symbol)
                with self.lock:
                    self.prices[symbol.replace('/', '')] = {
                        'last': float(ticker.get('last') or 0),
                        'bid': float(ticker.get('bid') or 0),
                        'ask': float(ticker.get('ask') or 0),
                        'time': time.time()
                    }
            except Exception as e:
                print(f"[WSS Ticker Error] {symbol}: {e}")
                await asyncio.sleep(5) # Backoff on error

    async def _watch_order_book_loop(self, symbol):
        """Continuous async loop for Level 2 Order Book"""
        while self.running:
            try:
                orderbook = await self.exchange.watch_order_book(symbol)
                with self.lock:
                    self.orderbooks[symbol] = orderbook
            except Exception as e:
                print(f"[WSS Depth Error] {symbol}: {e}")
                await asyncio.sleep(5)
