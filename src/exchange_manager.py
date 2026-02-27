import ccxt.pro as ccxtpro
import ccxt
import pandas as pd
import time
import os
import asyncio
import threading
from src.config import EXCHANGES, API_KEY, SECRET_KEY, DRY_RUN_MODE

class ExchangeManager:
    def __init__(self, exchange_id='binance'):
        from src.settings_manager import SettingsManager
        self.settings = SettingsManager()
        self.exchange_id = exchange_id or self.settings.get("EXCHANGE_ID", "binance")
        
        try:
            # Use ccxt.pro for WebSocket support
            exchange_class = getattr(ccxtpro, self.exchange_id)
            exchange_params = {
                'enableRateLimit': True,
                'timeout': 30000,
                'options': {
                    'recvWindow': 60000,  # 60 seconds tolerance for clock skew
                    'adjustForTimeDifference': True,  # Auto-sync with server time
                }
            }
            
            # Load keys from SettingsManager (which handles settings.json)
            prefix = self.exchange_id.upper()
            api_key = self.settings.get(f"{prefix}_API_KEY", "")
            secret_key = self.settings.get(f"{prefix}_SECRET_KEY", "")
            
            # Fallback to generic keys if specific ones are empty
            if not api_key: api_key = self.settings.get("API_KEY", "")
            if not secret_key: secret_key = self.settings.get("SECRET_KEY", "")

            if api_key and secret_key:
                exchange_params['apiKey'] = api_key
                # Support loading Ed25519 Private Key from file path or raw string
                if os.path.exists(secret_key):
                    with open(secret_key, 'r') as f:
                        exchange_params['secret'] = f.read()
                else:
                    exchange_params['secret'] = secret_key
            
            self.exchange = exchange_class(exchange_params)
            
            # Cloud/Railway: Use sandbox (testnet) if configured
            use_sandbox = os.environ.get('USE_SANDBOX', '').lower() in ('true', '1', 'yes')
            if use_sandbox:
                self.exchange.set_sandbox_mode(True)
                print(f"[Exchange] Sandbox/testnet mode enabled for {self.exchange_id}")
                
        except Exception as e:
            print(f"[Exchange] Init warning (will retry on first API call): {e}")
            # Still create a basic exchange object so the bot can start
            exchange_class = getattr(ccxtpro, self.exchange_id)
            self.exchange = exchange_class({'enableRateLimit': True})
        
        self.ws_manager = None  # WebSocket Manager for real-time prices
        
        # Start a dedicated event loop in a background thread for CCXT Pro async calls
        self.loop = asyncio.new_event_loop()
        self.thread = threading.Thread(target=self._start_background_loop, args=(self.loop,), daemon=True)
        self.thread.start()

    def _start_background_loop(self, loop):
        asyncio.set_event_loop(loop)
        loop.run_forever()

    def _run_async(self, coroutine):
        """Helper to run async ccxt.pro functions synchronously from the main thread"""
        future = asyncio.run_coroutine_threadsafe(coroutine, self.loop)
        return future.result()

    def reconnect(self):
        """
        Re-initializes the exchange connection.
        Useful for self-healing contentions.
        """
        print(f"[Exchange] Reconnecting to {self.exchange_id}...")
        self.__init__(self.exchange_id)

    def fetch_ohlcv(self, symbol, timeframe='1h', limit=100):
        try:
            ohlcv = self._run_async(self.exchange.fetch_ohlcv(symbol, timeframe, limit=limit))
            df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            return df
        except Exception as e:
            print(f"Error fetching data for {symbol}: {e}")
            return pd.DataFrame()

    def set_ws_manager(self, ws_manager):
        """
        Link a WebSocket Manager for real-time price updates.
        """
        self.ws_manager = ws_manager
        print(f"[Exchange] WebSocket Manager linked to {self.exchange_id}")

    def get_market_price(self, symbol):
        """
        Get current market price. Prioritizes WebSocket cache (0 latency).
        """
        # 1. Try WebSocket Cache
        if self.ws_manager and self.ws_manager.get_price(symbol):
            return self.ws_manager.get_price(symbol)

        # 2. Fallback to REST API / Watch Ticker
        try:
            ticker = self._run_async(self.exchange.fetch_ticker(symbol))
            return ticker['last']
        except Exception as e:
            if "Ed25519" in str(e):
                pass
            else:
                print(f"[PRICE ERROR] {symbol}: {e}")
            return None

    def place_order(self, symbol, side, amount, price=None, order_type='market'):
        """
        Places an order.
        If DRY_RUN_MODE is True, it just prints the order.
        """
        if DRY_RUN_MODE:
            print(f"[DRY RUN] Would place {side.upper()} order for {amount} {symbol} @ {price if price else 'MARKET'}")
            return {'id': 'dry_run_id', 'status': 'closed', 'filled': amount}
        
        # Real Order Execution
        try:
            if order_type == 'market':
                return self._run_async(self.exchange.create_market_order(symbol, side, amount))
            elif order_type == 'limit':
                return self._run_async(self.exchange.create_limit_order(symbol, side, amount, price))
        except Exception as e:
            print(f"Error placing order for {symbol}: {e}")
            return None

    def place_limit_order_with_fallback(self, symbol, side, amount, timeout_seconds=30):
        """
        Place a limit order at current bid/ask price with timeout fallback to market order.
        Reduces slippage by attempting to fill at the book price first.
        
        Args:
            symbol: Trading pair (e.g., 'BTC/USDT')
            side: 'buy' or 'sell'
            amount: Amount to trade
            timeout_seconds: Seconds to wait before falling back to market order
        
        Returns:
            Order result dict or None
        """
        if DRY_RUN_MODE:
            price = self.get_market_price(symbol)
            print(f"[DRY RUN] Would place LIMIT {side.upper()} {amount:.6f} {symbol} at ${price:.6f}")
            return {'id': 'dry_run_limit', 'status': 'filled', 'price': price}
        
        try:
            import time
            
            # Get current order book to find best price
            order_book = self._run_async(self.exchange.fetch_order_book(symbol, limit=5))
            
            if side == 'buy':
                # Place limit at best bid (top of buy orders)
                limit_price = order_book['bids'][0][0] if order_book['bids'] else None
            else:
                # Place limit at best ask (top of sell orders)
                limit_price = order_book['asks'][0][0] if order_book['asks'] else None
            
            if not limit_price:
                print(f"[LIMIT ORDER] No order book data, falling back to market order")
                return self._run_async(self.exchange.create_market_order(symbol, side, amount))
            
            print(f"[LIMIT ORDER] Placing {side.upper()} {amount:.6f} {symbol} at ${limit_price:.6f}")
            order = self._run_async(self.exchange.create_limit_order(symbol, side, amount, limit_price))
            
            if not order:
                return self._run_async(self.exchange.create_market_order(symbol, side, amount))
            
            order_id = order['id']
            
            # Wait for fill with periodic checks
            elapsed = 0
            check_interval = 5  # Check every 5 seconds
            while elapsed < timeout_seconds:
                time.sleep(check_interval)
                elapsed += check_interval
                
                try:
                    order_status = self._run_async(self.exchange.fetch_order(order_id, symbol))
                    if order_status['status'] == 'closed':
                        print(f"[LIMIT ORDER] ✅ Filled at ${order_status.get('average', limit_price):.6f}")
                        return order_status
                    elif order_status['status'] == 'canceled':
                        print(f"[LIMIT ORDER] ❌ Order was cancelled externally")
                        return None
                except Exception as e:
                    print(f"[LIMIT ORDER] Status check error: {e}")
            
            # Timeout: Cancel limit and place market order
            try:
                self._run_async(self.exchange.cancel_order(order_id, symbol))
                print(f"[LIMIT ORDER] ⏰ Timeout ({timeout_seconds}s). Cancelled limit, placing market order...")
            except Exception as e:
                print(f"[LIMIT ORDER] Cancel error: {e}")
            
            return self._run_async(self.exchange.create_market_order(symbol, side, amount))
            
        except Exception as e:
            print(f"[LIMIT ORDER] Error: {e}. Falling back to market order.")
            try:
                return self._run_async(self.exchange.create_market_order(symbol, side, amount))
            except Exception as me:
                print(f"[MARKET ORDER FALLBACK] Error: {me}")
                return None

    def _load_api_keys(self):
        """
        Loads API keys from environment variables.
        Supports specific keys: {EXCHANGE}_API_KEY (e.g. BINANCE_API_KEY)
        Falls back to generic: API_KEY
        """
        # 1. Try Specific Keys first (e.g. BINANCE_API_KEY)
        prefix = self.exchange_id.upper()
        self.api_key = os.getenv(f'{prefix}_API_KEY')
        self.secret_key = os.getenv(f'{prefix}_SECRET_KEY')
        
        # 2. Fallback to Generic Keys
        if not self.api_key:
            self.api_key = os.getenv('API_KEY')
        if not self.secret_key:
            self.secret_key = os.getenv('SECRET_KEY')

        if not self.api_key or not self.secret_key:
            # Only warn if not in dry run mode, or simple warning
            # print(f"Warning: No keys found for {self.exchange_id}. Private endpoints will fail.")
            pass
        
        # Handle Private Key file path if necessary (for Ed25519)

    def fetch_balance(self):
        """
        Fetches account balance.
        """
        try:
            return self._run_async(self.exchange.fetch_balance())
        except Exception as e:
            print(f"Error fetching balance: {e}")
            return None

    def place_oco_order(self, symbol, amount, tp_price, sl_price):
        """
        Places an OCO (One-Cancels-the-Other) order for TP and SL.
        Side is SELL (assuming we just bought).
        """
        if DRY_RUN_MODE:
            print(f"[DRY RUN] Would place OCO SELL for {amount} {symbol} | TP: {tp_price} | SL: {sl_price}")
            return {'id': 'dry_run_oco'}

        try:
            # Binance Specific OCO Implementation
            # CCXT create_order('oco') is hit or miss depending on version/exchange mapping.
            # We use the raw endpoint for certainty.
            if self.exchange_id == 'binance':
                market = self.exchange.market(symbol)
                # Raw params for Binance POST /api/v3/order/oco
                params = {
                    'symbol': market['id'],
                    'side': 'SELL',
                    'quantity': self.exchange.amount_to_precision(symbol, amount),
                    'price': self.exchange.price_to_precision(symbol, tp_price),       # TP Limit Price
                    'stopPrice': self.exchange.price_to_precision(symbol, sl_price),   # SL Trigger
                    'stopLimitPrice': self.exchange.price_to_precision(symbol, sl_price), # SL Limit
                    'stopLimitTimeInForce': 'GTC'
                }
                return self._run_async(self.exchange.private_post_order_oco(params))
            else:
                # Generic fallback for other exchanges (KuCoin etc might not support this specific call)
                print(f"OCO not explicitly implemented for {self.exchange_id}, trying generic...")
                return self._run_async(self.exchange.create_order(symbol, 'oco', 'limit', amount, tp_price, params={
                    'stopPrice': sl_price,
                    'stopLimitPrice': sl_price,
                }))

        except Exception as e:
            print(f"Error placing OCO for {symbol}: {e}")
            # Fallback: Just place a Stop Loss (Safety First)
            try:
                print("Fallback: Placing standard Stop Loss Limit...")
                return self._run_async(self.exchange.create_order(symbol, 'stop_loss_limit', 'sell', amount, sl_price, params={'stopPrice': sl_price}))
            except Exception as inner_e:
                print(f"Critial: Failed to place fallback SL: {inner_e}")
                return None

    def fetch_open_orders(self, symbol=None):
        """Fetches currently open limit/stop orders."""
        try:
            if not self.exchange.apiKey: return []
            return self._run_async(self.exchange.fetch_open_orders(symbol))
        except Exception as e:
            print(f"Error fetching open orders: {e}")
            return []

    def get_top_symbols(self, limit=100, quote='USDT', min_price=0, max_price=float('inf')):
        """
        Fetches top trading pairs by 24h volume.
        Auto-filters to exclude non-trading pairs (like ETFs or weird pairs if needed).
        Supports price filtering (e.g. only coins < $1).
        """
        try:
            # DEBUG: Print what quote currency we're scanning for
            print(f"[Exchange] Scanning for {quote} pairs (limit={limit}, price={min_price}-{max_price})")
            
            # 1. Load markets
            self._run_async(self.exchange.load_markets())
            
            # 2. Get 24h tickers
            tickers = self._run_async(self.exchange.fetch_tickers())
            
            # 3. Filter and Sort
            valid_pairs = []
            
            for symbol, data in tickers.items():
                # Filter by Quote Currency (e.g. /USDT)
                if not symbol.endswith(f"/{quote}"):
                    continue
                    
                # Exclude leveraged tokens usually (UP/DOWN/BULL/BEAR)
                base = symbol.split('/')[0]
                if 'UP' in base or 'DOWN' in base or 'BULL' in base or 'BEAR' in base:
                    continue
                
                # Exclude stablecoins - we don't want to trade stablecoins themselves
                STABLECOINS = {
                    'USDC', 'BUSD', 'DAI', 'TUSD', 'PAX', 'USDP', 'GUSD', 'FRAX',
                    'LUSD', 'SUSD', 'MIM', 'UST', 'USTC', 'CUSD', 'EURS', 'EURT',
                    'FDUSD', 'RLUSD', 'PYUSD', 'EURC', 'XSGD', 'BIDR', 'IDRT',
                    'UAH', 'BRL', 'ARS', 'AEUR', 'USDD', 'USDJ', 'USDN', 'USDK',
                    'RSR', 'TRIBE', 'FEI', 'USDS', 'DUSD', 'HUSD', 'OUSD', 'VUSD'
                }
                if base.upper() in STABLECOINS:
                    continue
                
                # Price Filter
                last_price = data.get('last')
                if last_price is None: continue
                
                if last_price < min_price or last_price > max_price:
                    continue
                    
                quote_vol = data.get('quoteVolume') or 0
                valid_pairs.append({
                    'symbol': symbol,
                    'volume': quote_vol
                })
            
            # 4. Sort by Volume Descending using 24h Quote Volume
            valid_pairs.sort(key=lambda x: x['volume'], reverse=True)
            
            # 5. Return top N
            top_symbols = [x['symbol'] for x in valid_pairs[:limit]]
            print(f"[Exchange] Fetched top {len(top_symbols)} {quote} pairs by volume (Price: {min_price}-{max_price}).")
            return top_symbols
            
        except Exception as e:
            print(f"Error fetching top symbols: {e}")
            # Fallback to a default list based on quote currency
            if quote == 'BTC':
                return ['ETH/BTC', 'LTC/BTC', 'XRP/BTC', 'ADA/BTC', 'BNB/BTC']
            elif quote == 'ETH':
                return ['LTC/ETH', 'XRP/ETH', 'BNB/ETH', 'ADA/ETH', 'SOL/ETH']
            elif quote == 'BNB':
                return ['ETH/BNB', 'LTC/BNB', 'XRP/BNB', 'ADA/BNB', 'SOL/BNB']
            else:
                # Default to USDT
                return [f'BTC/{quote}', f'ETH/{quote}', f'SOL/{quote}', f'BNB/{quote}', f'XRP/{quote}']
