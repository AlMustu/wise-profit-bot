"""
Smart Order Execution (SOR)
Institutional Multi-Exchange Routing + TWAP/VWAP Algorithms.
"""
import time
import threading
import os
import ccxt
from datetime import datetime, timedelta
from typing import List, Dict


class SmartOrderExecutor:
    """
    Institutional-grade Smart Order Router (SOR).
    Features:
    - Multi-Exchange Liquidity Routing (Binance, KuCoin, Kraken)
    - TWAP (Time-Weighted Average Price)
    - VWAP (Volume-Weighted Average Price)
    - Iceberg (Hidden size)
    """
    
    def __init__(self, primary_exchange=None):
        self.exchange = primary_exchange # Primary fallback (ExchangeManager instance)
        self.routing_exchanges = {}
        
        # Try to initialize multiple exchanges for SOR
        self._init_sor_exchanges()
        
        # Active executions
        self.active_orders: List[dict] = []
        
        # Execution history
        self.history: List[dict] = []
        
    def _init_sor_exchanges(self):
        """Initializes supplementary exchanges for liquidity aggregation."""
        supported_dexs = ['binance', 'kucoin', 'kraken']
        for ex_id in supported_dexs:
            api_key = os.getenv(f"{ex_id.upper()}_API_KEY") or os.getenv("API_KEY")
            secret_key = os.getenv(f"{ex_id.upper()}_SECRET_KEY") or os.getenv("SECRET_KEY")
            
            if api_key and secret_key:
                try:
                    ex_class = getattr(ccxt, ex_id)
                    ex_instance = ex_class({
                        'apiKey': api_key,
                        'secret': secret_key,
                        'enableRateLimit': True
                    })
                    self.routing_exchanges[ex_id] = ex_instance
                    print(f"[SOR] Linked {ex_id.capitalize()} for Smart Routing.")
                except Exception as e:
                    print(f"[SOR] Failed to link {ex_id}: {e}")
                    
    def execute_sor_market_order(self, symbol: str, side: str, amount: float) -> dict:
        """
        Smart Order Routing: Scans all connected exchange Order Books.
        Routes the market order to the exchange with the lowest slippage.
        """
        if not self.routing_exchanges:
            # Fallback to standard execution if no multi-exchange setup
            print(f"[SOR] No supplementary exchanges found. Routing to primary.")
            return self.exchange.place_order(symbol, side, amount)
            
        best_exchange = None
        best_price = float('inf') if side == 'buy' else 0.0
        
        print(f"[SOR] Scanning liquidity across {len(self.routing_exchanges)} exchanges for {amount} {symbol}...")
        
        for name, ex in self.routing_exchanges.items():
            try:
                # Fetch Level 2 Order Book
                ob = ex.fetch_order_book(symbol, limit=20)
                book = ob['asks'] if side == 'buy' else ob['bids']
                
                # Calculate True Weighted Average Price for this size (Simulated Slippage)
                remaining = amount
                cost = 0.0
                
                for price, vol in book:
                    take = min(remaining, vol)
                    cost += take * price
                    remaining -= take
                    if remaining <= 0:
                        break
                        
                if remaining > 0:
                    continue # Not enough liquidity on this exchange
                    
                avg_fill_price = cost / amount
                
                if side == 'buy' and avg_fill_price < best_price:
                    best_price = avg_fill_price
                    best_exchange = name
                elif side == 'sell' and avg_fill_price > best_price:
                    best_price = avg_fill_price
                    best_exchange = name
                    
            except Exception as e:
                continue
                
        if not best_exchange:
            print("[SOR] Liquidity scan failed. Routing to primary.")
            return self.exchange.place_order(symbol, side, amount)
            
        print(f"[SOR] Best price found on {best_exchange.capitalize()} @ ~${best_price:.2f}. Executing.")
        try:
            order = self.routing_exchanges[best_exchange].create_market_order(symbol, side, amount)
            return order
        except Exception as e:
            print(f"[SOR] Execution failed on {best_exchange}: {e}. Falling back.")
            return self.exchange.place_order(symbol, side, amount)
    
    def execute_twap(self, symbol: str, side: str, total_amount: float,
                     duration_minutes: int, num_slices: int = 10) -> dict:
        """
        Execute TWAP order - split order evenly over time.
        """
        slice_amount = total_amount / num_slices
        interval_seconds = (duration_minutes * 60) / num_slices
        
        execution = {
            'id': f"twap_{datetime.now().strftime('%H%M%S')}",
            'type': 'TWAP',
            'symbol': symbol,
            'side': side,
            'total_amount': total_amount,
            'slices': num_slices,
            'slice_amount': slice_amount,
            'interval': interval_seconds,
            'duration': duration_minutes,
            'filled': 0,
            'avg_price': 0,
            'status': 'ACTIVE',
            'started': datetime.now().isoformat()
        }
        
        self.active_orders.append(execution)
        
        # Start execution thread
        def execute():
            prices = []
            for i in range(num_slices):
                if execution['status'] != 'ACTIVE':
                    break
                
                try:
                    # Use SOR to get the best price for each slice
                    order = self.execute_sor_market_order(symbol, side.lower(), slice_amount)
                    
                    execution['filled'] += slice_amount
                    if order and isinstance(order, dict):
                         prices.append(order.get('average', order.get('price', 0)))
                    
                except Exception as e:
                    execution['errors'] = execution.get('errors', [])
                    execution['errors'].append(str(e))
                
                if i < num_slices - 1:
                    time.sleep(interval_seconds)
            
            execution['status'] = 'COMPLETED'
            execution['avg_price'] = sum(prices) / len(prices) if prices else 0
            execution['completed'] = datetime.now().isoformat()
            self.history.append(execution)
        
        thread = threading.Thread(target=execute, daemon=True)
        thread.start()
        
        return execution
    
    def execute_vwap(self, symbol: str, side: str, total_amount: float,
                     duration_minutes: int) -> dict:
        """
        Execute VWAP order - weight slices by historical volume profile.
        """
        # Get volume profile
        try:
            df = self.exchange.fetch_ohlcv(symbol, '1h', 24)
            volumes = df['volume'].tolist()
            total_volume = sum(volumes)
            
            # Weight slices by volume
            volume_weights = [v / total_volume for v in volumes[-duration_minutes:]] if total_volume > 0 else []
            
            if not volume_weights:
                volume_weights = [1/10] * 10  # Default equal
                
        except:
            volume_weights = [1/10] * 10
        
        num_slices = len(volume_weights)
        interval_seconds = (duration_minutes * 60) / num_slices
        
        execution = {
            'id': f"vwap_{datetime.now().strftime('%H%M%S')}",
            'type': 'VWAP',
            'symbol': symbol,
            'side': side,
            'total_amount': total_amount,
            'slices': num_slices,
            'volume_weights': volume_weights[:5],  # First 5 for display
            'status': 'ACTIVE',
            'filled': 0,
            'started': datetime.now().isoformat()
        }
        
        self.active_orders.append(execution)
        
        # Start execution
        def execute():
            prices = []
            for i, weight in enumerate(volume_weights):
                if execution['status'] != 'ACTIVE':
                    break
                
                slice_amount = total_amount * weight
                
                try:
                    # Use SOR to get the best price for each slice
                    order = self.execute_sor_market_order(symbol, side.lower(), slice_amount)
                    
                    execution['filled'] += slice_amount
                    if order and isinstance(order, dict):
                        prices.append(order.get('average', order.get('price', 0)))
                    
                except Exception as e:
                    pass
                
                if i < len(volume_weights) - 1:
                    time.sleep(interval_seconds)
            
            execution['status'] = 'COMPLETED'
            execution['avg_price'] = sum(prices) / len(prices) if prices else 0
            self.history.append(execution)
        
        thread = threading.Thread(target=execute, daemon=True)
        thread.start()
        
        return execution
    
    def execute_iceberg(self, symbol: str, side: str, total_amount: float,
                        visible_amount: float, price: float = None) -> dict:
        """
        Execute Iceberg order - only show small visible portion.
        """
        if visible_amount >= total_amount:
            visible_amount = total_amount / 5
        
        num_slices = int(total_amount / visible_amount)
        
        execution = {
            'id': f"iceberg_{datetime.now().strftime('%H%M%S')}",
            'type': 'ICEBERG',
            'symbol': symbol,
            'side': side,
            'total_amount': total_amount,
            'visible_amount': visible_amount,
            'hidden_amount': total_amount - visible_amount,
            'slices': num_slices,
            'price': price,
            'filled': 0,
            'status': 'ACTIVE',
            'started': datetime.now().isoformat()
        }
        
        self.active_orders.append(execution)
        
        # Execute visible portions
        def execute():
            remaining = total_amount
            prices = []
            
            while remaining > 0 and execution['status'] == 'ACTIVE':
                slice_size = min(visible_amount, remaining)
                
                try:
                    if price:
                        order = self.exchange.exchange.create_limit_order(
                            symbol, side.lower(), slice_size, price
                        )
                        # Wait for fill
                        time.sleep(5)
                    else:
                        order = self.exchange.exchange.create_market_order(
                            symbol, side.lower(), slice_size
                        )
                    
                    execution['filled'] += slice_size
                    remaining -= slice_size
                    prices.append(order.get('average', order.get('price', price or 0)))
                    
                except Exception as e:
                    time.sleep(2)
            
            execution['status'] = 'COMPLETED'
            execution['avg_price'] = sum(prices) / len(prices) if prices else 0
            self.history.append(execution)
        
        thread = threading.Thread(target=execute, daemon=True)
        thread.start()
        
        return execution
    
    def cancel_execution(self, execution_id: str) -> dict:
        """
        Cancel an active execution.
        """
        for order in self.active_orders:
            if order['id'] == execution_id:
                order['status'] = 'CANCELLED'
                return {'success': True, 'filled': order['filled']}
        
        return {'error': 'Execution not found'}
    
    def get_active_executions(self) -> List[dict]:
        """
        Get all active executions.
        """
        return [o for o in self.active_orders if o['status'] == 'ACTIVE']
    
    def get_execution_history(self, limit: int = 20) -> List[dict]:
        """
        Get execution history.
        """
        return self.history[-limit:]
