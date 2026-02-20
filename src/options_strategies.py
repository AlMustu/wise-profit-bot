"""
Options Strategies
Analyze and trade options for hedging and income.
"""
from datetime import datetime
from typing import List


class OptionsAnalyzer:
    """
    Options strategy analyzer and executor.
    Features:
    - Covered calls
    - Protective puts
    - Straddle detection
    - Greeks calculation
    """
    
    def __init__(self, exchange=None):
        self.exchange = exchange
        
        # Active strategies
        self.strategies = []
        
        # Options data cache
        self.options_cache = {}
    
    def get_options_chain(self, symbol: str) -> dict:
        """
        Get options chain for a symbol.
        """
        try:
            # Deribit-style options fetch
            # Most CEXes don't have options - this is for Deribit/FTX style
            markets = self.exchange.exchange.load_markets()
            
            options = []
            for market_id, market in markets.items():
                if market.get('option') and symbol.split('/')[0] in market_id:
                    options.append({
                        'symbol': market_id,
                        'strike': market.get('strike'),
                        'type': market.get('optionType'),
                        'expiry': market.get('expiry')
                    })
            
            self.options_cache[symbol] = options
            
            return {
                'symbol': symbol,
                'options_count': len(options),
                'options': options[:20]  # First 20
            }
            
        except Exception as e:
            return {'error': str(e), 'note': 'Exchange may not support options'}
    
    def analyze_covered_call(self, spot_symbol: str, amount: float, 
                             target_premium_pct: float = 0.02) -> dict:
        """
        Analyze covered call opportunity.
        Sell calls against held spot position for premium income.
        """
        try:
            # Get current spot price
            ticker = self.exchange.exchange.fetch_ticker(spot_symbol)
            spot_price = ticker['last']
            
            # Find suitable call option
            # Strike should be above current price (OTM)
            base = spot_symbol.split('/')[0]
            
            # Simulated analysis (real implementation needs options chain)
            otm_pct = 0.05  # 5% OTM strike
            strike_price = spot_price * (1 + otm_pct)
            
            # Estimate premium (simplified)
            days_to_expiry = 7
            implied_vol = 0.6  # 60% IV typical for crypto
            premium_pct = implied_vol * (days_to_expiry / 365) ** 0.5 * 0.4
            premium = spot_price * premium_pct
            
            # Annualized return if called away
            if_called_profit = (strike_price - spot_price) + premium
            if_called_return = if_called_profit / spot_price * (365 / days_to_expiry) * 100
            
            return {
                'strategy': 'COVERED_CALL',
                'spot_price': round(spot_price, 2),
                'strike': round(strike_price, 2),
                'premium': round(premium, 2),
                'premium_pct': round(premium_pct * 100, 2),
                'max_profit': round(if_called_profit * amount, 2),
                'annualized_return': round(if_called_return, 1),
                'days_to_expiry': days_to_expiry,
                'risk': 'Limited upside if price moons'
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def analyze_protective_put(self, spot_symbol: str, amount: float,
                               protection_pct: float = 0.1) -> dict:
        """
        Analyze protective put for downside protection.
        Buy puts to protect spot holdings.
        """
        try:
            ticker = self.exchange.exchange.fetch_ticker(spot_symbol)
            spot_price = ticker['last']
            
            # Strike at protection level
            strike_price = spot_price * (1 - protection_pct)
            
            # Estimate put premium
            days_to_expiry = 30
            implied_vol = 0.6
            put_premium_pct = implied_vol * (days_to_expiry / 365) ** 0.5 * 0.3
            premium = spot_price * put_premium_pct
            
            position_value = spot_price * amount
            total_premium = premium * amount
            break_even = spot_price + premium
            max_loss = (spot_price - strike_price + premium) * amount
            
            return {
                'strategy': 'PROTECTIVE_PUT',
                'spot_price': round(spot_price, 2),
                'strike': round(strike_price, 2),
                'premium': round(premium, 2),
                'total_cost': round(total_premium, 2),
                'cost_pct': round(put_premium_pct * 100, 2),
                'break_even': round(break_even, 2),
                'max_loss': round(max_loss, 2),
                'protection': f"Protected below ${strike_price:.2f}",
                'days_to_expiry': days_to_expiry
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def analyze_straddle(self, symbol: str, amount_usd: float) -> dict:
        """
        Analyze straddle for volatility play.
        Buy both call and put at same strike.
        """
        try:
            ticker = self.exchange.exchange.fetch_ticker(symbol)
            price = ticker['last']
            
            # ATM straddle
            strike = price
            days = 7
            iv = 0.6
            
            # Premium for both legs
            premium_pct = iv * (days / 365) ** 0.5 * 0.8
            total_premium = price * premium_pct * 2  # Both legs
            
            # Break-even points
            upper_be = strike * (1 + premium_pct)
            lower_be = strike * (1 - premium_pct)
            
            amount = amount_usd / total_premium
            
            return {
                'strategy': 'STRADDLE',
                'strike': round(strike, 2),
                'total_premium': round(total_premium, 2),
                'premium_pct': round(premium_pct * 100 * 2, 2),
                'upper_breakeven': round(upper_be, 2),
                'lower_breakeven': round(lower_be, 2),
                'move_needed': round(premium_pct * 100 * 2, 1),
                'max_loss': round(amount_usd, 2),
                'potential': 'Unlimited if big move',
                'best_for': 'Expected volatility event'
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def calculate_greeks(self, spot_price: float, strike: float, 
                         days: int, iv: float, is_call: bool) -> dict:
        """
        Calculate option Greeks (simplified Black-Scholes).
        """
        import math
        
        T = days / 365
        r = 0.05  # Risk-free rate
        
        if T <= 0:
            return {'expired': True}
        
        try:
            d1 = (math.log(spot_price / strike) + (r + iv**2 / 2) * T) / (iv * math.sqrt(T))
            d2 = d1 - iv * math.sqrt(T)
            
            # Simplified normal CDF
            def norm_cdf(x):
                return (1 + math.erf(x / math.sqrt(2))) / 2
            
            def norm_pdf(x):
                return math.exp(-x**2 / 2) / math.sqrt(2 * math.pi)
            
            # Delta
            if is_call:
                delta = norm_cdf(d1)
            else:
                delta = norm_cdf(d1) - 1
            
            # Gamma
            gamma = norm_pdf(d1) / (spot_price * iv * math.sqrt(T))
            
            # Theta (per day)
            theta = -(spot_price * norm_pdf(d1) * iv) / (2 * math.sqrt(T)) / 365
            
            # Vega
            vega = spot_price * norm_pdf(d1) * math.sqrt(T) / 100
            
            return {
                'delta': round(delta, 4),
                'gamma': round(gamma, 6),
                'theta': round(theta, 4),
                'vega': round(vega, 4),
                'interpretation': {
                    'delta': f"Price moves ${abs(delta):.2f} per $1 spot move",
                    'theta': f"Loses ${abs(theta):.2f} per day from decay"
                }
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def get_strategy_recommendations(self, symbol: str, 
                                     market_view: str) -> List[dict]:
        """
        Get recommended options strategies based on market view.
        """
        recommendations = []
        
        if market_view == 'BULLISH':
            recommendations = [
                {'strategy': 'COVERED_CALL', 'reason': 'Generate income while bullish'},
                {'strategy': 'BULL_CALL_SPREAD', 'reason': 'Limited risk bullish play'}
            ]
        elif market_view == 'BEARISH':
            recommendations = [
                {'strategy': 'PROTECTIVE_PUT', 'reason': 'Protect long positions'},
                {'strategy': 'BEAR_PUT_SPREAD', 'reason': 'Limited risk bearish play'}
            ]
        elif market_view == 'VOLATILE':
            recommendations = [
                {'strategy': 'STRADDLE', 'reason': 'Profit from big moves either direction'},
                {'strategy': 'STRANGLE', 'reason': 'Cheaper volatility play'}
            ]
        elif market_view == 'NEUTRAL':
            recommendations = [
                {'strategy': 'IRON_CONDOR', 'reason': 'Profit from range-bound market'},
                {'strategy': 'COVERED_CALL', 'reason': 'Generate income in sideways market'}
            ]
        
        return recommendations
