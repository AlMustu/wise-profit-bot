"""
Portfolio Insurance
Automated hedging and protection strategies.
"""
from datetime import datetime
from typing import List


class PortfolioInsurance:
    """
    Automated portfolio protection.
    Features:
    - Downside protection
    - Hedging strategies
    - Risk limits
    """
    
    def __init__(self, exchange=None):
        self.exchange = exchange
        
        # Insurance positions
        self.hedges: List[dict] = []
        
        # Settings
        self.max_portfolio_loss = 0.10  # Max 10% loss
        self.hedge_ratio = 0.20         # Hedge 20% of portfolio
        self.trigger_drawdown = 0.05    # Trigger at 5% drawdown
        
        # Portfolio tracking
        self.portfolio_peak = 0
        self.current_value = 0
    
    def update_portfolio_value(self, value: float):
        """
        Update current portfolio value.
        """
        self.current_value = value
        
        if value > self.portfolio_peak:
            self.portfolio_peak = value
    
    def check_drawdown(self) -> dict:
        """
        Check current drawdown from peak.
        """
        if self.portfolio_peak <= 0:
            return {'drawdown': 0}
        
        drawdown = (self.portfolio_peak - self.current_value) / self.portfolio_peak
        
        return {
            'peak': round(self.portfolio_peak, 2),
            'current': round(self.current_value, 2),
            'drawdown_pct': round(drawdown * 100, 2),
            'trigger_hedge': drawdown >= self.trigger_drawdown,
            'max_reached': drawdown >= self.max_portfolio_loss
        }
    
    def calculate_hedge_size(self) -> dict:
        """
        Calculate required hedge size.
        """
        hedge_value = self.current_value * self.hedge_ratio
        
        return {
            'portfolio_value': self.current_value,
            'hedge_ratio': self.hedge_ratio,
            'hedge_value': round(hedge_value, 2),
            'recommended_instrument': 'Short BTC perpetual'
        }
    
    def create_hedge(self, symbol: str, size: float, 
                    hedge_type: str = 'short') -> dict:
        """
        Create a hedge position.
        """
        hedge = {
            'id': f"hedge_{len(self.hedges)}",
            'symbol': symbol,
            'size': size,
            'type': hedge_type,
            'created': datetime.now().isoformat(),
            'status': 'ACTIVE'
        }
        
        self.hedges.append(hedge)
        
        return hedge
    
    def calculate_protection_cost(self, value: float, 
                                  protection_pct: float = 0.10) -> dict:
        """
        Calculate cost of put option protection.
        """
        # Simplified Black-Scholes approximation
        # Real options would use actual market prices
        
        volatility = 0.60  # 60% annual vol typical for crypto
        time_to_expiry = 30 / 365  # 30 days
        
        # Rough put premium estimate
        premium_pct = volatility * (time_to_expiry ** 0.5) * 0.4
        premium = value * premium_pct
        
        return {
            'portfolio_value': value,
            'protection_level': f"{(1-protection_pct)*100:.0f}% of value",
            'estimated_premium': round(premium, 2),
            'premium_pct': round(premium_pct * 100, 2),
            'break_even_drop': round((premium_pct + protection_pct) * 100, 2)
        }
    
    def buy_put_protection(self, symbol: str, value: float,
                          strike_pct: float = 0.90) -> dict:
        """
        Buy put option protection.
        """
        cost = self.calculate_protection_cost(value)
        
        hedge = {
            'id': f"put_{len(self.hedges)}",
            'type': 'PUT_OPTION',
            'symbol': symbol,
            'protected_value': value,
            'strike_pct': strike_pct,
            'premium': cost['estimated_premium'],
            'created': datetime.now().isoformat(),
            'status': 'ACTIVE'
        }
        
        self.hedges.append(hedge)
        
        return {
            'hedge': hedge,
            'note': 'Options require Deribit or similar exchange'
        }
    
    def create_collar(self, symbol: str, value: float,
                     put_strike: float = 0.90,
                     call_strike: float = 1.15) -> dict:
        """
        Create a collar strategy (buy put, sell call).
        """
        # Cost of put
        put_cost = self.calculate_protection_cost(value, 1 - put_strike)
        
        # Premium from selling call (rough estimate)
        call_premium = value * 0.05
        
        net_cost = put_cost['estimated_premium'] - call_premium
        
        hedge = {
            'id': f"collar_{len(self.hedges)}",
            'type': 'COLLAR',
            'symbol': symbol,
            'protected_value': value,
            'put_strike': put_strike,
            'call_strike': call_strike,
            'net_cost': max(0, net_cost),
            'max_loss': f"{(1-put_strike)*100:.0f}%",
            'max_gain': f"{(call_strike-1)*100:.0f}%",
            'status': 'ACTIVE'
        }
        
        self.hedges.append(hedge)
        
        return hedge
    
    def auto_hedge(self) -> dict:
        """
        Automatically hedge if drawdown trigger hit.
        """
        drawdown = self.check_drawdown()
        
        if not drawdown.get('trigger_hedge'):
            return {'action': 'NONE', 'drawdown': drawdown['drawdown_pct']}
        
        hedge_size = self.calculate_hedge_size()
        
        # Create hedge
        hedge = self.create_hedge('BTC/USDT', hedge_size['hedge_value'], 'short')
        
        return {
            'action': 'HEDGED',
            'drawdown': drawdown['drawdown_pct'],
            'hedge': hedge
        }
    
    def close_hedge(self, hedge_id: str) -> dict:
        """
        Close a hedge position.
        """
        hedge = next((h for h in self.hedges if h['id'] == hedge_id), None)
        
        if not hedge:
            return {'error': 'Hedge not found'}
        
        hedge['status'] = 'CLOSED'
        hedge['closed'] = datetime.now().isoformat()
        
        return {'closed': True, 'hedge': hedge}
    
    def get_active_hedges(self) -> List[dict]:
        """
        Get active hedge positions.
        """
        return [h for h in self.hedges if h['status'] == 'ACTIVE']
    
    def get_protection_summary(self) -> dict:
        """
        Get summary of portfolio protection.
        """
        active = self.get_active_hedges()
        
        total_protected = sum(h.get('protected_value', h.get('size', 0)) for h in active)
        
        return {
            'portfolio_value': self.current_value,
            'total_protected': total_protected,
            'protection_ratio': round(total_protected / self.current_value, 2) if self.current_value > 0 else 0,
            'active_hedges': len(active),
            'current_drawdown': self.check_drawdown()
        }
