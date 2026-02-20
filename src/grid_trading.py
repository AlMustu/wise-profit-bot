"""
Grid Trading Bot
Automated grid trading for ranging markets.
"""
from datetime import datetime
from typing import List


class GridTradingBot:
    """
    Automated grid trading for sideways markets.
    Features:
    - Configurable grid levels
    - Auto buy low, sell high within grid
    - Profit tracking per grid
    """
    
    def __init__(self, exchange=None):
        self.exchange = exchange
        
        # Active grids
        self.grids = {}
    
    def create_grid(self, symbol: str, lower_price: float, upper_price: float,
                    num_grids: int, total_investment: float) -> dict:
        """
        Create a new grid trading setup.
        """
        if num_grids < 2:
            return {'error': 'Need at least 2 grid levels'}
        
        # Calculate grid levels
        price_range = upper_price - lower_price
        grid_step = price_range / (num_grids - 1)
        
        grid_levels = []
        for i in range(num_grids):
            price = lower_price + (i * grid_step)
            grid_levels.append(round(price, 8))
        
        # Calculate amount per grid
        amount_per_grid = total_investment / num_grids
        
        grid_id = f"grid_{symbol.replace('/', '')}_{datetime.now().strftime('%H%M%S')}"
        
        self.grids[grid_id] = {
            'id': grid_id,
            'symbol': symbol,
            'lower': lower_price,
            'upper': upper_price,
            'levels': grid_levels,
            'num_grids': num_grids,
            'grid_step': round(grid_step, 8),
            'amount_per_grid': round(amount_per_grid, 2),
            'total_investment': total_investment,
            'orders': [],
            'filled_buys': [],
            'filled_sells': [],
            'profit': 0,
            'status': 'ACTIVE',
            'created': datetime.now().isoformat()
        }
        
        return self.grids[grid_id]
    
    def place_grid_orders(self, grid_id: str) -> dict:
        """
        Place all grid orders on exchange.
        """
        grid = self.grids.get(grid_id)
        if not grid:
            return {'error': 'Grid not found'}
        
        try:
            # Get current price
            ticker = self.exchange.exchange.fetch_ticker(grid['symbol'])
            current_price = ticker['last']
            
            orders_placed = []
            
            for level in grid['levels']:
                # Calculate amount
                amount = grid['amount_per_grid'] / level
                
                if level < current_price:
                    # Place buy order below current price
                    order = self.exchange.exchange.create_limit_order(
                        grid['symbol'], 'buy', amount, level
                    )
                    orders_placed.append({
                        'type': 'BUY',
                        'price': level,
                        'amount': amount,
                        'order_id': order.get('id')
                    })
                elif level > current_price:
                    # Place sell order above current price
                    order = self.exchange.exchange.create_limit_order(
                        grid['symbol'], 'sell', amount, level
                    )
                    orders_placed.append({
                        'type': 'SELL',
                        'price': level,
                        'amount': amount,
                        'order_id': order.get('id')
                    })
            
            grid['orders'] = orders_placed
            
            return {
                'success': True,
                'orders_placed': len(orders_placed),
                'current_price': current_price
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def check_and_replace_orders(self, grid_id: str) -> dict:
        """
        Check filled orders and place replacement orders.
        """
        grid = self.grids.get(grid_id)
        if not grid or grid['status'] != 'ACTIVE':
            return {'status': 'INACTIVE'}
        
        try:
            # Check each order
            for order in grid['orders']:
                order_info = self.exchange.exchange.fetch_order(
                    order['order_id'], grid['symbol']
                )
                
                if order_info['status'] == 'closed':
                    # Order filled
                    if order['type'] == 'BUY':
                        grid['filled_buys'].append(order)
                        
                        # Place sell order one grid up
                        sell_price = order['price'] + grid['grid_step']
                        if sell_price <= grid['upper']:
                            new_order = self.exchange.exchange.create_limit_order(
                                grid['symbol'], 'sell', order['amount'], sell_price
                            )
                            grid['orders'].append({
                                'type': 'SELL',
                                'price': sell_price,
                                'amount': order['amount'],
                                'order_id': new_order.get('id')
                            })
                    
                    elif order['type'] == 'SELL':
                        grid['filled_sells'].append(order)
                        
                        # Calculate profit for this grid
                        profit = grid['grid_step'] * order['amount']
                        grid['profit'] += profit
                        
                        # Place buy order one grid down
                        buy_price = order['price'] - grid['grid_step']
                        if buy_price >= grid['lower']:
                            new_order = self.exchange.exchange.create_limit_order(
                                grid['symbol'], 'buy', order['amount'], buy_price
                            )
                            grid['orders'].append({
                                'type': 'BUY',
                                'price': buy_price,
                                'amount': order['amount'],
                                'order_id': new_order.get('id')
                            })
                    
                    # Remove filled order from list
                    grid['orders'].remove(order)
            
            return {
                'total_profit': round(grid['profit'], 4),
                'buys_filled': len(grid['filled_buys']),
                'sells_filled': len(grid['filled_sells']),
                'active_orders': len(grid['orders'])
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def stop_grid(self, grid_id: str) -> dict:
        """
        Stop a grid and cancel all orders.
        """
        grid = self.grids.get(grid_id)
        if not grid:
            return {'error': 'Grid not found'}
        
        try:
            cancelled = 0
            for order in grid['orders']:
                try:
                    self.exchange.exchange.cancel_order(order['order_id'], grid['symbol'])
                    cancelled += 1
                except:
                    pass
            
            grid['status'] = 'STOPPED'
            grid['stopped_at'] = datetime.now().isoformat()
            
            return {
                'success': True,
                'cancelled_orders': cancelled,
                'total_profit': round(grid['profit'], 4)
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def get_grid_status(self, grid_id: str) -> dict:
        """
        Get detailed grid status.
        """
        grid = self.grids.get(grid_id)
        if not grid:
            return {'error': 'Grid not found'}
        
        return {
            'id': grid['id'],
            'symbol': grid['symbol'],
            'range': f"${grid['lower']} - ${grid['upper']}",
            'num_grids': grid['num_grids'],
            'grid_step': grid['grid_step'],
            'status': grid['status'],
            'profit': round(grid['profit'], 4),
            'buys_filled': len(grid['filled_buys']),
            'sells_filled': len(grid['filled_sells']),
            'active_orders': len(grid['orders'])
        }
    
    def get_all_grids(self) -> List[dict]:
        """
        Get status of all grids.
        """
        return [self.get_grid_status(gid) for gid in self.grids.keys()]
    
    def calculate_optimal_grid(self, symbol: str, days: int = 30) -> dict:
        """
        Calculate optimal grid parameters based on historical data.
        """
        try:
            df = self.exchange.fetch_ohlcv(symbol, '1d', days)
            
            high = df['high'].max()
            low = df['low'].min()
            avg_range = (df['high'] - df['low']).mean()
            
            # Optimal grids = range / avg daily range
            optimal_grids = int((high - low) / avg_range)
            optimal_grids = max(5, min(optimal_grids, 50))
            
            return {
                'symbol': symbol,
                'suggested_lower': round(low * 0.98, 4),
                'suggested_upper': round(high * 1.02, 4),
                'suggested_grids': optimal_grids,
                'avg_daily_range': round(avg_range, 4),
                'historical_high': round(high, 4),
                'historical_low': round(low, 4)
            }
            
        except Exception as e:
            return {'error': str(e)}
