"""
DeFi Lending Optimizer
Rotates idle stablecoins into the highest yielding DeFi protocols.
"""
import requests
import logging
from datetime import datetime
from typing import List


class LendingOptimizer:
    """
    Tier 4 Module: DeFi Lending Optimizer
    Finds the best stablecoin yields on Aave/Compound and rotates capital.
    """
    
    def __init__(self):
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger("LendingOptimizer")
        
        # DefiLlama Yields API
        self.yields_url = "https://yields.llama.fi/pools"
        
        # Tracked positions
        self.positions: List[dict] = []
        
        # Risk thresholds
        self.min_apy = 3.0
        self.min_tvl_usd = 50_000_000 # Only safe, deep pools
        
        import src.config as cfg
        self.enabled = getattr(cfg, 'STRATEGY_LENDING', False)
    
    def get_lending_rates(self, asset: str = 'USDC') -> List[dict]:
        """
        Get lending rates across top protocols.
        """
        if not self.enabled: return []
            
        try:
            response = requests.get(self.yields_url, timeout=15)
            data = response.json()
            
            rates = []
            
            for pool in data.get('data', []):
                symbol = pool.get('symbol', '').upper()
                
                if asset.upper() not in symbol:
                    continue
                
                # Filter for lending pools
                if pool.get('category', '').lower() not in ['lending', 'lend-borrow']:
                    continue
                
                apy = pool.get('apy', 0)
                tvl = pool.get('tvlUsd', 0)
                
                if apy >= self.min_apy and tvl >= self.min_tvl_usd:
                    rates.append({
                        'protocol': pool.get('project'),
                        'chain': pool.get('chain'),
                        'symbol': pool.get('symbol'),
                        'apy': round(apy, 2),
                        'tvl': tvl,
                        'pool_id': pool.get('pool')
                    })
            
            return sorted(rates, key=lambda x: x['apy'], reverse=True)[:10]
            
        except Exception as e:
            self.logger.error(f"[Lending] API Error: {e}")
            return []

    def execute_rotation(self, current_idle_usd: float, asset: str = 'USDC') -> dict:
        """
        Executes a capital rotation to the highest yielding safe pool.
        """
        import src.config as cfg
        self.enabled = getattr(cfg, 'STRATEGY_LENDING', False)
        
        if not self.enabled or current_idle_usd < 100:
            return {'success': False, 'reason': 'Disabled or insufficient capital'}
            
        rates = self.get_lending_rates(asset)
        if not rates:
            return {'success': False, 'reason': 'No safe yields found'}
            
        best = rates[0]
        
        # Check against current positions
        if self.positions:
             current_pos = self.positions[0]
             # Only rotate if the new APY is at least 2% better (covers gas fees)
             if best['apy'] < current_pos['apy'] + 2.0:
                  return {'success': False, 'reason': 'Yield spread too low to justify gas fees'}
                  
        # Emulate withdrawal from old pool
        if self.positions:
             old = self.positions.pop()
             self.logger.info(f"[🏦 LENDING] Withdrew ${old['amount']:.2f} from {old['protocol']} ({old['chain']})")
             
        # Emulate deposit to new pool
        new_position = {
             'id': f"pos_{len(self.positions)}",
             'protocol': best['protocol'],
             'chain': best['chain'],
             'asset': asset,
             'amount': current_idle_usd,
             'apy': best['apy'],
             'type': 'lend',
             'opened': datetime.now().isoformat()
        }
        
        self.positions.append(new_position)
        self.logger.info(f"[🏦 LENDING] Rotated ${current_idle_usd:.2f} into {best['protocol']} ({best['chain']}) at {best['apy']}% APY")
        
        return {'success': True, 'position': new_position}
        
    def get_portfolio_yield(self) -> dict:
        """
        Calculate total portfolio yield.
        """
        total_value = sum(p['amount'] for p in self.positions if p['type'] == 'lend')
        
        if total_value == 0:
            return {'total_value': 0, 'average_apy': 0}
        
        weighted_apy = sum(p['amount'] * p['apy'] for p in self.positions if p['type'] == 'lend')
        avg_apy = weighted_apy / total_value
        
        return {
            'total_value': round(total_value, 2),
            'average_apy': round(avg_apy, 2),
            'daily_yield': round(total_value * avg_apy / 365 / 100, 2),
            'monthly_yield': round(total_value * avg_apy / 12 / 100, 2),
            'positions': len(self.positions)
        }
