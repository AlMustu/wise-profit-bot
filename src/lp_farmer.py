"""
Liquidity Pool Farming
Auto-provide LP and harvest rewards.
"""
import requests
from datetime import datetime
from typing import List


class LPFarmer:
    """
    Automated liquidity pool farming.
    Features:
    - Find high APY pools
    - Auto-provide liquidity
    - Track impermanent loss
    - Auto-harvest rewards
    """
    
    def __init__(self, web3_provider: str = None):
        self.web3_provider = web3_provider
        
        # Active LP positions
        self.positions: List[dict] = []
        
        # Settings
        self.min_apr = 20        # Minimum 20% APR
        self.max_il_risk = 0.3   # Max 30% IL risk
        self.auto_compound = True
        self.harvest_threshold = 10  # Harvest when rewards > $10
    
    def get_top_pools(self, chain: str = 'ethereum') -> List[dict]:
        """
        Get top yielding LP pools.
        """
        try:
            # DefiLlama yields API
            url = "https://yields.llama.fi/pools"
            response = requests.get(url, timeout=15)
            data = response.json()
            
            pools = []
            
            for pool in data.get('data', []):
                if pool.get('chain', '').lower() == chain.lower():
                    apr = pool.get('apy', 0)
                    tvl = pool.get('tvlUsd', 0)
                    
                    if apr >= self.min_apr and tvl > 100000:
                        pools.append({
                            'pool': pool.get('pool'),
                            'project': pool.get('project'),
                            'symbol': pool.get('symbol'),
                            'apr': round(apr, 2),
                            'tvl': round(tvl, 0),
                            'chain': chain,
                            'il_risk': self._estimate_il_risk(pool.get('symbol', ''))
                        })
            
            return sorted(pools, key=lambda x: x['apr'], reverse=True)[:20]
            
        except Exception as e:
            return [{'error': str(e)}]
    
    def _estimate_il_risk(self, symbol: str) -> str:
        """
        Estimate impermanent loss risk based on pair.
        """
        symbol = symbol.upper()
        
        # Stablecoin pairs = low risk
        stables = ['USDT', 'USDC', 'DAI', 'BUSD', 'FRAX']
        if any(s in symbol for s in stables):
            stable_count = sum(1 for s in stables if s in symbol)
            if stable_count >= 2:
                return 'LOW'
        
        # ETH/BTC pairs = medium risk
        if 'ETH' in symbol and 'BTC' in symbol:
            return 'MEDIUM'
        
        # Major coins = medium risk
        majors = ['ETH', 'BTC', 'BNB', 'SOL']
        if any(m in symbol for m in majors):
            return 'MEDIUM'
        
        return 'HIGH'
    
    def calculate_impermanent_loss(self, price_ratio_change: float) -> float:
        """
        Calculate impermanent loss given price ratio change.
        
        price_ratio_change: e.g., 2.0 means one asset doubled vs the other
        """
        # IL formula: 2 * sqrt(r) / (1 + r) - 1
        r = price_ratio_change
        il = 2 * (r ** 0.5) / (1 + r) - 1
        return round(abs(il) * 100, 2)
    
    def add_position(self, pool_address: str, token_a: str, token_b: str,
                     amount_a: float, amount_b: float, entry_price_ratio: float):
        """
        Track an LP position.
        """
        position = {
            'id': f"lp_{len(self.positions)}",
            'pool': pool_address,
            'token_a': token_a,
            'token_b': token_b,
            'amount_a': amount_a,
            'amount_b': amount_b,
            'entry_ratio': entry_price_ratio,
            'entry_time': datetime.now().isoformat(),
            'rewards_claimed': 0,
            'status': 'ACTIVE'
        }
        
        self.positions.append(position)
        return position
    
    def check_position_il(self, position_id: str, current_ratio: float) -> dict:
        """
        Check impermanent loss for a position.
        """
        position = next((p for p in self.positions if p['id'] == position_id), None)
        if not position:
            return {'error': 'Position not found'}
        
        ratio_change = current_ratio / position['entry_ratio']
        il = self.calculate_impermanent_loss(ratio_change)
        
        return {
            'position_id': position_id,
            'entry_ratio': position['entry_ratio'],
            'current_ratio': current_ratio,
            'ratio_change': round(ratio_change, 4),
            'impermanent_loss_pct': il,
            'recommendation': 'EXIT' if il > 10 else 'HOLD'
        }
    
    def estimate_rewards(self, position_id: str, apr: float, days: int) -> dict:
        """
        Estimate rewards for a position.
        """
        position = next((p for p in self.positions if p['id'] == position_id), None)
        if not position:
            return {'error': 'Position not found'}
        
        # Estimate value
        total_value = position['amount_a'] + position['amount_b']  # Simplified
        
        daily_rate = apr / 365 / 100
        estimated_rewards = total_value * daily_rate * days
        
        return {
            'position_id': position_id,
            'apr': apr,
            'days': days,
            'estimated_rewards': round(estimated_rewards, 4),
            'should_harvest': estimated_rewards > self.harvest_threshold
        }
    
    def get_best_opportunities(self, amount_usd: float, 
                               risk_tolerance: str = 'MEDIUM') -> List[dict]:
        """
        Get best LP opportunities based on risk tolerance.
        """
        pools = self.get_top_pools()
        
        # Filter by risk
        if risk_tolerance == 'LOW':
            pools = [p for p in pools if p.get('il_risk') == 'LOW']
        elif risk_tolerance == 'MEDIUM':
            pools = [p for p in pools if p.get('il_risk') in ['LOW', 'MEDIUM']]
        
        # Calculate potential returns
        for pool in pools:
            daily_return = amount_usd * pool['apr'] / 365 / 100
            pool['daily_return'] = round(daily_return, 2)
            pool['monthly_return'] = round(daily_return * 30, 2)
        
        return pools[:10]
    
    def auto_compound(self, position_id: str) -> dict:
        """
        Auto-compound rewards back into LP.
        """
        # Would require Web3 integration
        return {
            'status': 'PENDING',
            'position_id': position_id,
            'note': 'Requires Web3 provider'
        }
    
    def harvest_rewards(self, position_id: str) -> dict:
        """
        Harvest rewards from LP.
        """
        # Would require Web3 integration
        return {
            'status': 'PENDING',
            'position_id': position_id,
            'note': 'Requires Web3 provider'
        }
    
    def exit_position(self, position_id: str) -> dict:
        """
        Exit an LP position.
        """
        position = next((p for p in self.positions if p['id'] == position_id), None)
        if not position:
            return {'error': 'Position not found'}
        
        position['status'] = 'EXITED'
        position['exit_time'] = datetime.now().isoformat()
        
        return {
            'status': 'EXITED',
            'position': position,
            'note': 'Web3 transaction required to actually exit'
        }
    
    def get_portfolio_summary(self) -> dict:
        """
        Get summary of all LP positions.
        """
        active = [p for p in self.positions if p['status'] == 'ACTIVE']
        
        return {
            'total_positions': len(active),
            'total_rewards_claimed': sum(p['rewards_claimed'] for p in self.positions),
            'active_positions': [{
                'id': p['id'],
                'pool': p['pool'],
                'pair': f"{p['token_a']}/{p['token_b']}"
            } for p in active]
        }
