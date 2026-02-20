"""
Lending Optimizer
Find best lending/borrowing rates across DeFi.
"""
import requests
from datetime import datetime
from typing import List


class LendingOptimizer:
    """
    Optimize lending across DeFi protocols.
    Features:
    - Rate comparison
    - Auto-rebalancing
    - Yield optimization
    """
    
    def __init__(self):
        # DefiLlama API
        self.yields_url = "https://yields.llama.fi/pools"
        
        # Tracked positions
        self.positions: List[dict] = []
        
        # Min APY threshold
        self.min_apy = 3.0
    
    def get_lending_rates(self, asset: str = 'USDC') -> List[dict]:
        """
        Get lending rates across protocols.
        """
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
                
                if apy >= self.min_apy:
                    rates.append({
                        'protocol': pool.get('project'),
                        'chain': pool.get('chain'),
                        'symbol': pool.get('symbol'),
                        'apy': round(apy, 2),
                        'tvl': pool.get('tvlUsd', 0),
                        'pool_id': pool.get('pool')
                    })
            
            return sorted(rates, key=lambda x: x['apy'], reverse=True)[:20]
            
        except Exception as e:
            return [{'error': str(e)}]
    
    def get_borrowing_rates(self, asset: str = 'USDC') -> List[dict]:
        """
        Get borrowing rates across protocols.
        """
        try:
            response = requests.get(self.yields_url, timeout=15)
            data = response.json()
            
            rates = []
            
            for pool in data.get('data', []):
                symbol = pool.get('symbol', '').upper()
                
                if asset.upper() not in symbol:
                    continue
                
                borrow_apy = pool.get('apyBorrow')
                
                if borrow_apy is not None:
                    rates.append({
                        'protocol': pool.get('project'),
                        'chain': pool.get('chain'),
                        'symbol': pool.get('symbol'),
                        'borrow_apy': round(abs(borrow_apy), 2),
                        'tvl': pool.get('tvlUsd', 0)
                    })
            
            return sorted(rates, key=lambda x: x['borrow_apy'])[:20]  # Lowest first
            
        except Exception as e:
            return [{'error': str(e)}]
    
    def find_best_yield(self, asset: str, amount_usd: float) -> dict:
        """
        Find best yield opportunity for an asset.
        """
        rates = self.get_lending_rates(asset)
        
        if not rates or 'error' in rates[0]:
            return {'error': 'Could not fetch rates'}
        
        best = rates[0]
        
        daily_yield = amount_usd * (best['apy'] / 365 / 100)
        monthly_yield = daily_yield * 30
        yearly_yield = amount_usd * (best['apy'] / 100)
        
        return {
            'asset': asset,
            'amount': amount_usd,
            'best_protocol': best['protocol'],
            'chain': best['chain'],
            'apy': best['apy'],
            'daily_yield': round(daily_yield, 2),
            'monthly_yield': round(monthly_yield, 2),
            'yearly_yield': round(yearly_yield, 2)
        }
    
    def find_arbitrage(self, asset: str = 'USDC') -> dict:
        """
        Find lending/borrowing arbitrage opportunities.
        """
        lending = self.get_lending_rates(asset)
        borrowing = self.get_borrowing_rates(asset)
        
        if not lending or not borrowing:
            return {'opportunity': False}
        
        if 'error' in lending[0] or 'error' in borrowing[0]:
            return {'error': 'Could not fetch rates'}
        
        best_lend = lending[0]['apy']
        cheapest_borrow = borrowing[0]['borrow_apy']
        
        spread = best_lend - cheapest_borrow
        
        if spread > 0:
            return {
                'opportunity': True,
                'spread': round(spread, 2),
                'lend_at': {
                    'protocol': lending[0]['protocol'],
                    'chain': lending[0]['chain'],
                    'apy': best_lend
                },
                'borrow_from': {
                    'protocol': borrowing[0]['protocol'],
                    'chain': borrowing[0]['chain'],
                    'apy': cheapest_borrow
                },
                'strategy': 'Borrow, deposit, earn spread'
            }
        
        return {'opportunity': False, 'spread': round(spread, 2)}
    
    def add_position(self, protocol: str, chain: str, asset: str,
                    amount: float, apy: float, position_type: str = 'lend'):
        """
        Track a lending/borrowing position.
        """
        position = {
            'id': f"pos_{len(self.positions)}",
            'protocol': protocol,
            'chain': chain,
            'asset': asset,
            'amount': amount,
            'apy': apy,
            'type': position_type,
            'opened': datetime.now().isoformat()
        }
        
        self.positions.append(position)
        return position
    
    def check_rebalance(self) -> List[dict]:
        """
        Check if positions should be rebalanced for better rates.
        """
        recommendations = []
        
        for position in self.positions:
            if position['type'] != 'lend':
                continue
            
            current_apy = position['apy']
            asset = position['asset']
            
            # Get current best rates
            rates = self.get_lending_rates(asset)
            
            if rates and 'error' not in rates[0]:
                best_apy = rates[0]['apy']
                
                # Recommend if 20%+ better rate available
                if best_apy > current_apy * 1.2:
                    recommendations.append({
                        'position_id': position['id'],
                        'current_protocol': position['protocol'],
                        'current_apy': current_apy,
                        'best_protocol': rates[0]['protocol'],
                        'best_apy': best_apy,
                        'improvement': round(best_apy - current_apy, 2),
                        'action': 'REBALANCE'
                    })
        
        return recommendations
    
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
