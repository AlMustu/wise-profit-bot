"""
Advanced Position Scaling
Pyramid and scale positions systematically.
"""
from datetime import datetime
from typing import List


class PositionScaler:
    """
    Advanced position scaling strategies.
    Features:
    - Pyramid into winners
    - Scale out gradually
    - Anti-martingale system
    """
    
    def __init__(self, exchange=None, db=None):
        self.exchange = exchange
        self.db = db
        
        # Scaling configurations
        self.scale_in_levels = [1.0, 0.5, 0.25]  # % of base position
        self.scale_out_levels = [0.25, 0.25, 0.25, 0.25]  # Exit in 4 parts
        
        # Price triggers (% move to add/exit)
        self.add_trigger_pct = 0.02    # Add after 2% profit
        self.exit_trigger_pct = 0.01   # Exit every 1% profit
        
        # Active positions being scaled
        self.positions: List[dict] = []
    
    def open_scaled_position(self, symbol: str, side: str, 
                             base_amount: float, entry_price: float) -> dict:
        """
        Open a position with scaling plan.
        """
        position = {
            'id': f"pos_{datetime.now().strftime('%H%M%S')}",
            'symbol': symbol,
            'side': side,
            'base_amount': base_amount,
            'entry_price': entry_price,
            'current_amount': base_amount,
            'scale_in_count': 1,
            'scale_out_count': 0,
            'avg_entry': entry_price,
            'total_invested': base_amount * entry_price,
            'status': 'ACTIVE',
            'opened': datetime.now().isoformat()
        }
        
        self.positions.append(position)
        
        return position
    
    def check_scale_in(self, position_id: str, current_price: float) -> dict:
        """
        Check if we should add to winning position.
        """
        position = self._get_position(position_id)
        if not position or position['status'] != 'ACTIVE':
            return {'action': 'NONE'}
        
        entry = position['entry_price']
        side = position['side']
        
        # Calculate profit percentage
        if side == 'BUY':
            profit_pct = (current_price - entry) / entry
        else:
            profit_pct = (entry - current_price) / entry
        
        # Check if profit exceeds trigger
        trigger = self.add_trigger_pct * position['scale_in_count']
        
        if profit_pct >= trigger and position['scale_in_count'] < len(self.scale_in_levels):
            scale_idx = position['scale_in_count']
            add_amount = position['base_amount'] * self.scale_in_levels[scale_idx]
            
            return {
                'action': 'SCALE_IN',
                'amount': add_amount,
                'current_profit_pct': round(profit_pct * 100, 2),
                'scale_level': scale_idx + 1
            }
        
        return {'action': 'HOLD', 'profit_pct': round(profit_pct * 100, 2)}
    
    def execute_scale_in(self, position_id: str, amount: float, price: float) -> dict:
        """
        Execute scale-in (pyramid).
        """
        position = self._get_position(position_id)
        if not position:
            return {'error': 'Position not found'}
        
        # Update position
        old_invested = position['total_invested']
        new_invested = amount * price
        
        position['current_amount'] += amount
        position['total_invested'] += new_invested
        position['avg_entry'] = position['total_invested'] / position['current_amount']
        position['scale_in_count'] += 1
        
        return {
            'success': True,
            'new_amount': position['current_amount'],
            'new_avg_entry': round(position['avg_entry'], 4),
            'scale_level': position['scale_in_count']
        }
    
    def check_scale_out(self, position_id: str, current_price: float) -> dict:
        """
        Check if we should take partial profits.
        """
        position = self._get_position(position_id)
        if not position or position['status'] != 'ACTIVE':
            return {'action': 'NONE'}
        
        entry = position['avg_entry']
        side = position['side']
        
        # Calculate profit percentage
        if side == 'BUY':
            profit_pct = (current_price - entry) / entry
        else:
            profit_pct = (entry - current_price) / entry
        
        # Check exit triggers
        exit_count = position['scale_out_count']
        trigger = (exit_count + 1) * self.exit_trigger_pct
        
        if profit_pct >= trigger and exit_count < len(self.scale_out_levels):
            exit_pct = self.scale_out_levels[exit_count]
            exit_amount = position['current_amount'] * exit_pct
            
            return {
                'action': 'SCALE_OUT',
                'amount': exit_amount,
                'exit_pct': exit_pct,
                'profit_pct': round(profit_pct * 100, 2),
                'scale_level': exit_count + 1
            }
        
        return {'action': 'HOLD', 'profit_pct': round(profit_pct * 100, 2)}
    
    def execute_scale_out(self, position_id: str, amount: float, price: float) -> dict:
        """
        Execute scale-out (partial exit).
        """
        position = self._get_position(position_id)
        if not position:
            return {'error': 'Position not found'}
        
        # Calculate P&L for this exit
        pnl = (price - position['avg_entry']) * amount
        if position['side'] == 'SELL':
            pnl = -pnl
        
        position['current_amount'] -= amount
        position['scale_out_count'] += 1
        
        # Check if fully exited
        if position['current_amount'] <= 0 or position['scale_out_count'] >= len(self.scale_out_levels):
            position['status'] = 'CLOSED'
            position['closed'] = datetime.now().isoformat()
        
        return {
            'success': True,
            'remaining_amount': position['current_amount'],
            'pnl': round(pnl, 4),
            'scale_level': position['scale_out_count'],
            'fully_closed': position['status'] == 'CLOSED'
        }
    
    def anti_martingale(self, symbol: str, last_trade_won: bool, 
                        base_amount: float) -> float:
        """
        Anti-martingale position sizing.
        Increase size after wins, decrease after losses.
        """
        if last_trade_won:
            # Increase by 50% after win
            return base_amount * 1.5
        else:
            # Decrease by 33% after loss
            return base_amount * 0.67
    
    def _get_position(self, position_id: str) -> dict:
        """
        Get position by ID.
        """
        for pos in self.positions:
            if pos['id'] == position_id:
                return pos
        return None
    
    def get_active_positions(self) -> List[dict]:
        """
        Get all active positions.
        """
        return [p for p in self.positions if p['status'] == 'ACTIVE']
    
    def get_position_status(self, position_id: str, current_price: float) -> dict:
        """
        Get detailed position status.
        """
        position = self._get_position(position_id)
        if not position:
            return {'error': 'Not found'}
        
        entry = position['avg_entry']
        amount = position['current_amount']
        side = position['side']
        
        if side == 'BUY':
            pnl = (current_price - entry) * amount
            pnl_pct = (current_price - entry) / entry * 100
        else:
            pnl = (entry - current_price) * amount
            pnl_pct = (entry - current_price) / entry * 100
        
        return {
            'id': position_id,
            'symbol': position['symbol'],
            'side': side,
            'amount': amount,
            'avg_entry': round(entry, 4),
            'current_price': current_price,
            'pnl': round(pnl, 4),
            'pnl_pct': round(pnl_pct, 2),
            'scale_in_level': position['scale_in_count'],
            'scale_out_level': position['scale_out_count'],
            'status': position['status']
        }
