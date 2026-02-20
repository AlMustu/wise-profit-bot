"""
Position Hedging
Automatically hedge positions to reduce risk.
"""
from datetime import datetime


class PositionHedger:
    """
    Manages position hedging for risk reduction.
    Features:
    - Auto-hedge with inverse positions
    - Delta-neutral strategies
    - Correlation-based hedging
    """
    
    def __init__(self, exchange=None):
        self.exchange = exchange
        
        # Hedge settings
        self.auto_hedge = False
        self.hedge_ratio = 0.5  # Hedge 50% of position
        self.hedge_threshold = 500  # Hedge positions > $500
        
        # Active hedges
        self.active_hedges = {}
    
    def calculate_hedge(self, symbol: str, position_size: float, 
                        position_side: str) -> dict:
        """
        Calculate required hedge for a position.
        """
        # Determine hedge side (opposite of position)
        hedge_side = 'SELL' if position_side == 'BUY' else 'BUY'
        
        # Calculate hedge amount
        hedge_amount = position_size * self.hedge_ratio
        
        return {
            'original_position': {
                'symbol': symbol,
                'size': position_size,
                'side': position_side
            },
            'hedge': {
                'symbol': symbol,
                'size': hedge_amount,
                'side': hedge_side,
                'ratio': self.hedge_ratio
            }
        }
    
    def get_correlated_hedge(self, symbol: str, position_value_usd: float) -> dict:
        """
        Find correlated asset for hedging.
        """
        # Common correlation pairs
        correlations = {
            'BTC/USDT': {'hedge': 'ETH/USDT', 'ratio': 0.85},
            'ETH/USDT': {'hedge': 'BTC/USDT', 'ratio': 0.85},
            'SOL/USDT': {'hedge': 'ETH/USDT', 'ratio': 0.75},
            'AVAX/USDT': {'hedge': 'ETH/USDT', 'ratio': 0.70},
        }
        
        if symbol in correlations:
            corr = correlations[symbol]
            
            # Adjust hedge size based on correlation
            hedge_value = position_value_usd * self.hedge_ratio * corr['ratio']
            
            return {
                'hedge_symbol': corr['hedge'],
                'hedge_value_usd': round(hedge_value, 2),
                'correlation': corr['ratio'],
                'note': f"Short {corr['hedge']} to hedge {symbol} long"
            }
        
        return {
            'hedge_symbol': None,
            'note': 'No correlated hedge available'
        }
    
    def calculate_delta(self, positions: list) -> dict:
        """
        Calculate portfolio delta (net exposure).
        """
        total_long = 0
        total_short = 0
        
        for pos in positions:
            value = pos.get('value_usd', 0)
            if pos.get('side') == 'LONG':
                total_long += value
            else:
                total_short += value
        
        net_delta = total_long - total_short
        
        return {
            'total_long_usd': round(total_long, 2),
            'total_short_usd': round(total_short, 2),
            'net_delta_usd': round(net_delta, 2),
            'is_neutral': abs(net_delta) < total_long * 0.1 if total_long > 0 else True
        }
    
    def get_delta_neutral_hedge(self, positions: list) -> dict:
        """
        Calculate hedge needed for delta-neutral portfolio.
        """
        delta = self.calculate_delta(positions)
        
        if delta['is_neutral']:
            return {
                'action': 'NONE',
                'reason': 'Portfolio is already delta-neutral'
            }
        
        net = delta['net_delta_usd']
        
        if net > 0:
            # Long exposure - need to short
            return {
                'action': 'SHORT',
                'amount_usd': round(abs(net), 2),
                'symbol': 'BTC/USDT',  # Default to BTC short
                'reason': f"Net long ${net:,.0f} - short to neutralize"
            }
        else:
            # Short exposure - need to long
            return {
                'action': 'LONG',
                'amount_usd': round(abs(net), 2),
                'symbol': 'BTC/USDT',
                'reason': f"Net short ${abs(net):,.0f} - long to neutralize"
            }
    
    def create_hedge(self, position_id: str, symbol: str, 
                     hedge_side: str, hedge_amount: float) -> dict:
        """
        Create and track a hedge position.
        """
        hedge_id = f"hedge_{position_id}_{datetime.now().strftime('%H%M%S')}"
        
        self.active_hedges[hedge_id] = {
            'id': hedge_id,
            'position_id': position_id,
            'symbol': symbol,
            'side': hedge_side,
            'amount': hedge_amount,
            'created': datetime.now().isoformat(),
            'status': 'ACTIVE'
        }
        
        return self.active_hedges[hedge_id]
    
    def close_hedge(self, hedge_id: str) -> dict:
        """
        Close a hedge position.
        """
        if hedge_id not in self.active_hedges:
            return {'error': 'Hedge not found'}
        
        hedge = self.active_hedges[hedge_id]
        hedge['status'] = 'CLOSED'
        hedge['closed_at'] = datetime.now().isoformat()
        
        return hedge
    
    def get_hedge_recommendations(self, positions: list) -> list:
        """
        Get hedge recommendations for current positions.
        """
        recommendations = []
        
        for pos in positions:
            if pos.get('value_usd', 0) < self.hedge_threshold:
                continue
            
            # Check if already hedged
            existing_hedge = None
            for h in self.active_hedges.values():
                if h['position_id'] == pos.get('id') and h['status'] == 'ACTIVE':
                    existing_hedge = h
                    break
            
            if existing_hedge:
                continue
            
            # Calculate hedge
            hedge = self.calculate_hedge(
                pos['symbol'],
                pos['amount'],
                pos['side']
            )
            
            recommendations.append({
                'position': pos,
                'recommended_hedge': hedge['hedge'],
                'reason': 'Position exceeds threshold'
            })
        
        return recommendations
    
    def get_portfolio_exposure(self, positions: list) -> dict:
        """
        Get overall portfolio exposure analysis.
        """
        delta = self.calculate_delta(positions)
        
        # Calculate exposure by asset
        by_asset = {}
        for pos in positions:
            base = pos.get('symbol', '').split('/')[0]
            if base not in by_asset:
                by_asset[base] = 0
            
            multiplier = 1 if pos.get('side') == 'LONG' else -1
            by_asset[base] += pos.get('value_usd', 0) * multiplier
        
        # Find concentration risks
        total = sum(abs(v) for v in by_asset.values())
        concentration = {
            k: round(abs(v) / total * 100, 1) if total > 0 else 0
            for k, v in by_asset.items()
        }
        
        return {
            'delta': delta,
            'by_asset': by_asset,
            'concentration': concentration,
            'active_hedges': len([h for h in self.active_hedges.values() if h['status'] == 'ACTIVE'])
        }
