"""
Market Making Bot
Provide liquidity and earn spread.
"""
from datetime import datetime
from typing import List


class MarketMaker:
    """
    Market making bot for earning spread.
    Features:
    - Place bid/ask orders around mid price
    - Manage inventory
    - Dynamic spread based on volatility
    """
    
    def __init__(self, exchange=None):
        self.exchange = exchange
        
        # Active market making configs
        self.configs = {}
        
        # Inventory tracking
        self.inventory = {}
        
        # Settings
        self.default_spread = 0.002  # 0.2% spread each side
        self.order_size_pct = 0.05   # 5% of balance per order
        self.max_inventory = 0.3     # Max 30% inventory imbalance
        self.num_levels = 3          # Number of order levels
    
    def start_making(self, symbol: str, spread: float = None, 
                     levels: int = None) -> dict:
        """
        Start market making for a symbol.
        """
        spread = spread or self.default_spread
        levels = levels or self.num_levels
        
        config_id = f"mm_{symbol.replace('/', '')}"
        
        self.configs[config_id] = {
            'id': config_id,
            'symbol': symbol,
            'spread': spread,
            'levels': levels,
            'status': 'ACTIVE',
            'orders': [],
            'trades': 0,
            'profit': 0,
            'started': datetime.now().isoformat()
        }
        
        # Place initial orders
        self._place_orders(config_id)
        
        return self.configs[config_id]
    
    def _place_orders(self, config_id: str) -> dict:
        """
        Place bid and ask orders around mid price.
        """
        config = self.configs.get(config_id)
        if not config or config['status'] != 'ACTIVE':
            return {'error': 'Config not active'}
        
        try:
            symbol = config['symbol']
            spread = config['spread']
            levels = config['levels']
            
            # Cancel existing orders
            self._cancel_orders(config_id)
            
            # Get order book for mid price
            ob = self.exchange.exchange.fetch_order_book(symbol, limit=5)
            best_bid = ob['bids'][0][0] if ob['bids'] else 0
            best_ask = ob['asks'][0][0] if ob['asks'] else 0
            mid_price = (best_bid + best_ask) / 2
            
            # Get balance
            balance = self.exchange.fetch_balance()
            base = symbol.split('/')[0]
            quote = symbol.split('/')[1]
            
            base_balance = balance.get(base, {}).get('free', 0) or 0
            quote_balance = balance.get(quote, {}).get('free', 0) or 0
            
            orders = []
            
            # Place orders at multiple levels
            for i in range(levels):
                level_spread = spread * (i + 1)
                
                # Bid order
                bid_price = mid_price * (1 - level_spread)
                bid_size = (quote_balance * self.order_size_pct) / bid_price
                
                if bid_size > 0:
                    try:
                        order = self.exchange.exchange.create_limit_order(
                            symbol, 'buy', bid_size, bid_price
                        )
                        orders.append({
                            'id': order.get('id'),
                            'side': 'BUY',
                            'price': bid_price,
                            'amount': bid_size
                        })
                    except:
                        pass
                
                # Ask order
                ask_price = mid_price * (1 + level_spread)
                ask_size = base_balance * self.order_size_pct
                
                if ask_size > 0:
                    try:
                        order = self.exchange.exchange.create_limit_order(
                            symbol, 'sell', ask_size, ask_price
                        )
                        orders.append({
                            'id': order.get('id'),
                            'side': 'SELL',
                            'price': ask_price,
                            'amount': ask_size
                        })
                    except:
                        pass
            
            config['orders'] = orders
            
            return {
                'success': True,
                'orders_placed': len(orders),
                'mid_price': mid_price
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def _cancel_orders(self, config_id: str):
        """
        Cancel all orders for a config.
        """
        config = self.configs.get(config_id)
        if not config:
            return
        
        for order in config.get('orders', []):
            try:
                self.exchange.exchange.cancel_order(order['id'], config['symbol'])
            except:
                pass
        
        config['orders'] = []
    
    def update_orders(self, config_id: str) -> dict:
        """
        Check fills and update orders.
        """
        config = self.configs.get(config_id)
        if not config or config['status'] != 'ACTIVE':
            return {'status': 'INACTIVE'}
        
        try:
            # Check for fills
            filled = 0
            for order in config['orders'][:]:
                try:
                    info = self.exchange.exchange.fetch_order(
                        order['id'], config['symbol']
                    )
                    
                    if info['status'] == 'closed':
                        filled += 1
                        config['trades'] += 1
                        
                        # Calculate profit (half spread per trade)
                        profit = order['amount'] * order['price'] * config['spread'] / 2
                        config['profit'] += profit
                        
                        config['orders'].remove(order)
                except:
                    pass
            
            # Replace orders if any filled
            if filled > 0:
                self._place_orders(config_id)
            
            return {
                'filled': filled,
                'total_trades': config['trades'],
                'total_profit': round(config['profit'], 4)
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def stop_making(self, config_id: str) -> dict:
        """
        Stop market making.
        """
        config = self.configs.get(config_id)
        if not config:
            return {'error': 'Config not found'}
        
        self._cancel_orders(config_id)
        config['status'] = 'STOPPED'
        
        return {
            'success': True,
            'total_trades': config['trades'],
            'total_profit': round(config['profit'], 4)
        }
    
    def get_inventory_status(self, symbol: str) -> dict:
        """
        Check inventory imbalance.
        """
        try:
            balance = self.exchange.fetch_balance()
            base = symbol.split('/')[0]
            quote = symbol.split('/')[1]
            
            base_balance = balance.get(base, {}).get('total', 0) or 0
            quote_balance = balance.get(quote, {}).get('total', 0) or 0
            
            # Get price for USD value
            ticker = self.exchange.exchange.fetch_ticker(symbol)
            price = ticker['last']
            
            base_value = base_balance * price
            total_value = base_value + quote_balance
            
            if total_value == 0:
                return {'imbalance': 0}
            
            imbalance = (base_value - quote_balance) / total_value
            
            needs_rebalance = abs(imbalance) > self.max_inventory
            
            return {
                'base_value': round(base_value, 2),
                'quote_value': round(quote_balance, 2),
                'imbalance': round(imbalance, 3),
                'needs_rebalance': needs_rebalance,
                'recommendation': 'SELL_BASE' if imbalance > 0 else 'BUY_BASE' if imbalance < 0 else 'BALANCED'
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def calculate_optimal_spread(self, symbol: str) -> dict:
        """
        Calculate optimal spread based on volatility.
        """
        try:
            df = self.exchange.fetch_ohlcv(symbol, '1h', 24)
            
            if df.empty:
                return {'spread': self.default_spread}
            
            # Calculate hourly volatility
            volatility = df['close'].pct_change().std()
            
            # Spread should be > volatility to avoid adverse selection
            optimal_spread = max(volatility * 2, 0.001)
            optimal_spread = min(optimal_spread, 0.01)  # Cap at 1%
            
            return {
                'symbol': symbol,
                'volatility': round(volatility * 100, 3),
                'optimal_spread': round(optimal_spread, 4),
                'spread_pct': round(optimal_spread * 100, 2)
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def get_all_configs(self) -> List[dict]:
        """
        Get all market making configs.
        """
        return [{
            'id': c['id'],
            'symbol': c['symbol'],
            'status': c['status'],
            'spread': c['spread'],
            'trades': c['trades'],
            'profit': round(c['profit'], 4)
        } for c in self.configs.values()]
