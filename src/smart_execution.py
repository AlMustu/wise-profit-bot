"""
Smart Order Execution
TWAP, VWAP, and Iceberg order algorithms.
"""
import time
import threading
from datetime import datetime, timedelta
from typing import List


class SmartOrderExecutor:
    """
    Institutional-grade order execution algorithms.
    Features:
    - TWAP (Time-Weighted Average Price)
    - VWAP (Volume-Weighted Average Price)
    - Iceberg (Hidden size)
    """
    
    def __init__(self, exchange=None):
        self.exchange = exchange
        
        # Active executions
        self.active_orders: List[dict] = []
        
        # Execution history
        self.history: List[dict] = []
    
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
                    order = self.exchange.exchange.create_market_order(
                        symbol, side.lower(), slice_amount
                    )
                    
                    execution['filled'] += slice_amount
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
                    order = self.exchange.exchange.create_market_order(
                        symbol, side.lower(), slice_amount
                    )
                    
                    execution['filled'] += slice_amount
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
