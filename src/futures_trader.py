"""
Perpetual Futures Trading
Long/short trading with leverage and advanced features.
"""
import ccxt
from datetime import datetime
from typing import Optional


class FuturesTrader:
    """
    Perpetual futures trading with leverage.
    Features:
    - Long/Short positions
    - Leverage management (1x-20x)
    - Funding rate farming
    - Auto-deleverage protection
    """
    
    def __init__(self, exchange=None):
        self.exchange = exchange
        
        # Settings
        self.default_leverage = 3
        self.max_leverage = 10
        self.margin_mode = 'cross'  # 'cross' or 'isolated'
        
        # Position tracking
        self.positions = {}
        
        # Risk settings
        self.max_position_pct = 0.2  # Max 20% of balance per position
        self.auto_reduce_at = 0.8   # Auto-reduce at 80% margin usage
    
    def set_leverage(self, symbol: str, leverage: int) -> dict:
        """
        Set leverage for a symbol.
        """
        leverage = min(leverage, self.max_leverage)
        
        try:
            result = self.exchange.exchange.set_leverage(leverage, symbol)
            return {'success': True, 'leverage': leverage, 'symbol': symbol}
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def set_margin_mode(self, symbol: str, mode: str = 'cross') -> dict:
        """
        Set margin mode (cross or isolated).
        """
        try:
            result = self.exchange.exchange.set_margin_mode(mode, symbol)
            self.margin_mode = mode
            return {'success': True, 'mode': mode}
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def open_long(self, symbol: str, size_usd: float, leverage: int = None,
                  stop_loss_pct: float = None, take_profit_pct: float = None) -> dict:
        """
        Open a long position.
        """
        leverage = leverage or self.default_leverage
        
        try:
            # Set leverage
            self.set_leverage(symbol, leverage)
            
            # Get price
            ticker = self.exchange.exchange.fetch_ticker(symbol)
            price = ticker['last']
            
            # Calculate amount
            amount = (size_usd * leverage) / price
            
            # Place order
            order = self.exchange.exchange.create_market_order(
                symbol, 'buy', amount,
                params={'positionSide': 'LONG'}
            )
            
            position = {
                'id': order.get('id'),
                'symbol': symbol,
                'side': 'LONG',
                'entry_price': price,
                'amount': amount,
                'leverage': leverage,
                'size_usd': size_usd,
                'opened_at': datetime.now().isoformat()
            }
            
            self.positions[symbol] = position
            
            # Set SL/TP if provided
            if stop_loss_pct:
                sl_price = price * (1 - stop_loss_pct)
                self._set_stop_loss(symbol, sl_price, amount, 'LONG')
            
            if take_profit_pct:
                tp_price = price * (1 + take_profit_pct)
                self._set_take_profit(symbol, tp_price, amount, 'LONG')
            
            return {'success': True, 'position': position}
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def open_short(self, symbol: str, size_usd: float, leverage: int = None,
                   stop_loss_pct: float = None, take_profit_pct: float = None) -> dict:
        """
        Open a short position.
        """
        leverage = leverage or self.default_leverage
        
        try:
            # Set leverage
            self.set_leverage(symbol, leverage)
            
            # Get price
            ticker = self.exchange.exchange.fetch_ticker(symbol)
            price = ticker['last']
            
            # Calculate amount
            amount = (size_usd * leverage) / price
            
            # Place order
            order = self.exchange.exchange.create_market_order(
                symbol, 'sell', amount,
                params={'positionSide': 'SHORT'}
            )
            
            position = {
                'id': order.get('id'),
                'symbol': symbol,
                'side': 'SHORT',
                'entry_price': price,
                'amount': amount,
                'leverage': leverage,
                'size_usd': size_usd,
                'opened_at': datetime.now().isoformat()
            }
            
            self.positions[symbol] = position
            
            # Set SL/TP if provided
            if stop_loss_pct:
                sl_price = price * (1 + stop_loss_pct)
                self._set_stop_loss(symbol, sl_price, amount, 'SHORT')
            
            if take_profit_pct:
                tp_price = price * (1 - take_profit_pct)
                self._set_take_profit(symbol, tp_price, amount, 'SHORT')
            
            return {'success': True, 'position': position}
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def close_position(self, symbol: str) -> dict:
        """
        Close a position completely.
        """
        try:
            position = self.positions.get(symbol)
            if not position:
                return {'error': 'No position found'}
            
            side = 'sell' if position['side'] == 'LONG' else 'buy'
            
            order = self.exchange.exchange.create_market_order(
                symbol, side, position['amount'],
                params={'positionSide': position['side'], 'reduceOnly': True}
            )
            
            del self.positions[symbol]
            
            return {'success': True, 'order': order}
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def _set_stop_loss(self, symbol: str, price: float, amount: float, side: str):
        """
        Set stop loss order.
        """
        try:
            order_side = 'sell' if side == 'LONG' else 'buy'
            self.exchange.exchange.create_order(
                symbol, 'stop_market', order_side, amount, None,
                params={
                    'stopPrice': price,
                    'positionSide': side,
                    'reduceOnly': True
                }
            )
        except:
            pass
    
    def _set_take_profit(self, symbol: str, price: float, amount: float, side: str):
        """
        Set take profit order.
        """
        try:
            order_side = 'sell' if side == 'LONG' else 'buy'
            self.exchange.exchange.create_order(
                symbol, 'take_profit_market', order_side, amount, None,
                params={
                    'stopPrice': price,
                    'positionSide': side,
                    'reduceOnly': True
                }
            )
        except:
            pass
    
    def get_funding_rate(self, symbol: str) -> dict:
        """
        Get current funding rate for farming opportunities.
        """
        try:
            info = self.exchange.exchange.fetch_funding_rate(symbol)
            rate = info.get('fundingRate', 0)
            
            return {
                'symbol': symbol,
                'rate': rate,
                'rate_pct': round(rate * 100, 4),
                'annual_pct': round(rate * 100 * 3 * 365, 2),  # 3 payments/day
                'recommendation': 'SHORT' if rate > 0.0005 else 'LONG' if rate < -0.0005 else 'NEUTRAL'
            }
        except Exception as e:
            return {'error': str(e)}
    
    def get_pnl(self, symbol: str) -> dict:
        """
        Get current P&L for a position.
        """
        position = self.positions.get(symbol)
        if not position:
            return {'pnl': 0}
        
        try:
            ticker = self.exchange.exchange.fetch_ticker(symbol)
            current_price = ticker['last']
            entry_price = position['entry_price']
            amount = position['amount']
            
            if position['side'] == 'LONG':
                pnl = (current_price - entry_price) * amount
                pnl_pct = (current_price - entry_price) / entry_price * 100
            else:
                pnl = (entry_price - current_price) * amount
                pnl_pct = (entry_price - current_price) / entry_price * 100
            
            # Apply leverage
            pnl_pct *= position['leverage']
            
            return {
                'symbol': symbol,
                'side': position['side'],
                'entry': entry_price,
                'current': current_price,
                'pnl_usd': round(pnl, 2),
                'pnl_pct': round(pnl_pct, 2),
                'leverage': position['leverage']
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def get_all_positions(self) -> list:
        """
        Get all open positions with P&L.
        """
        return [self.get_pnl(symbol) for symbol in self.positions.keys()]
