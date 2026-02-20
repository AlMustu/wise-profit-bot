"""
Staking Automation
Auto-stake for optimal rewards.
"""
import requests
from datetime import datetime
from typing import List


class StakingAutomation:
    """
    Automated staking across protocols.
    Features:
    - Best staking rates
    - Auto-compound
    - Unstake management
    """
    
    def __init__(self):
        # DefiLlama API
        self.yields_url = "https://yields.llama.fi/pools"
        
        # Staked positions
        self.positions: List[dict] = []
        
        # Settings
        self.min_apy = 5.0
        self.auto_compound = True
        self.compound_threshold = 10  # Compound when rewards > $10
    
    def get_staking_options(self, asset: str = None) -> List[dict]:
        """
        Get staking options across protocols.
        """
        try:
            response = requests.get(self.yields_url, timeout=15)
            data = response.json()
            
            options = []
            
            for pool in data.get('data', []):
                category = pool.get('category', '').lower()
                
                if 'staking' not in category and 'liquid' not in category:
                    continue
                
                symbol = pool.get('symbol', '')
                
                if asset and asset.upper() not in symbol.upper():
                    continue
                
                apy = pool.get('apy', 0)
                
                if apy >= self.min_apy:
                    options.append({
                        'protocol': pool.get('project'),
                        'chain': pool.get('chain'),
                        'symbol': symbol,
                        'apy': round(apy, 2),
                        'tvl': pool.get('tvlUsd', 0),
                        'type': 'liquid_staking' if 'liquid' in category else 'native_staking'
                    })
            
            return sorted(options, key=lambda x: x['apy'], reverse=True)[:20]
            
        except Exception as e:
            return [{'error': str(e)}]
    
    def get_best_staking(self, asset: str) -> dict:
        """
        Find best staking opportunity for an asset.
        """
        options = self.get_staking_options(asset)
        
        if not options or 'error' in options[0]:
            return {'error': 'No staking options found'}
        
        return options[0]
    
    def stake(self, protocol: str, chain: str, asset: str,
              amount: float, apy: float) -> dict:
        """
        Record a staking position.
        """
        position = {
            'id': f"stake_{len(self.positions)}",
            'protocol': protocol,
            'chain': chain,
            'asset': asset,
            'amount': amount,
            'apy': apy,
            'rewards_pending': 0,
            'rewards_claimed': 0,
            'staked_at': datetime.now().isoformat(),
            'status': 'ACTIVE'
        }
        
        self.positions.append(position)
        
        return position
    
    def check_rewards(self, position_id: str) -> dict:
        """
        Check pending rewards for a position.
        """
        position = next((p for p in self.positions if p['id'] == position_id), None)
        if not position:
            return {'error': 'Position not found'}
        
        # Calculate estimated rewards
        staked_at = datetime.fromisoformat(position['staked_at'])
        days_staked = (datetime.now() - staked_at).days
        
        daily_rate = position['apy'] / 365 / 100
        estimated_rewards = position['amount'] * daily_rate * days_staked
        
        position['rewards_pending'] = estimated_rewards
        
        should_compound = estimated_rewards >= self.compound_threshold
        
        return {
            'position_id': position_id,
            'days_staked': days_staked,
            'pending_rewards': round(estimated_rewards, 4),
            'should_compound': should_compound and self.auto_compound
        }
    
    def compound_rewards(self, position_id: str) -> dict:
        """
        Compound rewards back into stake.
        """
        position = next((p for p in self.positions if p['id'] == position_id), None)
        if not position:
            return {'error': 'Position not found'}
        
        rewards = position.get('rewards_pending', 0)
        
        if rewards < self.compound_threshold:
            return {'compounded': False, 'reason': 'Below threshold'}
        
        # Add rewards to principal
        position['amount'] += rewards
        position['rewards_claimed'] += rewards
        position['rewards_pending'] = 0
        
        return {
            'compounded': True,
            'amount_added': round(rewards, 4),
            'new_principal': round(position['amount'], 4)
        }
    
    def unstake(self, position_id: str) -> dict:
        """
        Unstake a position.
        """
        position = next((p for p in self.positions if p['id'] == position_id), None)
        if not position:
            return {'error': 'Position not found'}
        
        position['status'] = 'UNSTAKED'
        position['unstaked_at'] = datetime.now().isoformat()
        
        return {
            'unstaked': True,
            'position': position
        }
    
    def get_portfolio_summary(self) -> dict:
        """
        Get staking portfolio summary.
        """
        active = [p for p in self.positions if p['status'] == 'ACTIVE']
        
        total_staked = sum(p['amount'] for p in active)
        total_rewards = sum(p.get('rewards_pending', 0) + p.get('rewards_claimed', 0) for p in self.positions)
        
        if not active:
            return {'total_staked': 0, 'positions': 0}
        
        weighted_apy = sum(p['amount'] * p['apy'] for p in active) / total_staked
        
        return {
            'total_staked': round(total_staked, 2),
            'average_apy': round(weighted_apy, 2),
            'total_rewards': round(total_rewards, 2),
            'active_positions': len(active),
            'daily_rewards': round(total_staked * weighted_apy / 365 / 100, 2)
        }
    
    def auto_manage(self) -> List[dict]:
        """
        Auto-manage all positions (compound, rebalance).
        """
        actions = []
        
        for position in self.positions:
            if position['status'] != 'ACTIVE':
                continue
            
            # Check rewards
            rewards = self.check_rewards(position['id'])
            
            if rewards.get('should_compound'):
                result = self.compound_rewards(position['id'])
                actions.append({
                    'action': 'COMPOUND',
                    'position': position['id'],
                    'result': result
                })
        
        return actions
