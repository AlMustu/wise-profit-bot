"""
DEX Token Sniping
Detect and buy new token launches.
"""
import requests
from datetime import datetime
from typing import List


class DEXSniper:
    """
    Snipe new token launches on DEX.
    Features:
    - New pair detection
    - Liquidity monitoring
    - Fast execution
    - Rug pull protection
    """
    
    def __init__(self, web3_provider: str = None):
        self.web3_provider = web3_provider
        
        # DEX APIs
        self.dexscreener_url = "https://api.dexscreener.com/latest/dex"
        
        # Snipe settings
        self.min_liquidity = 10000  # Minimum $10k liquidity
        self.max_buy_tax = 10       # Max 10% buy tax
        self.max_sell_tax = 10      # Max 10% sell tax
        self.min_holders = 50       # Minimum holders
        
        # Watchlist
        self.watchlist: List[dict] = []
        
        # Sniped tokens
        self.sniped: List[dict] = []
        
        # Blacklist (known scams)
        self.blacklist = set()
    
    def scan_new_pairs(self, chain: str = 'ethereum') -> List[dict]:
        """
        Scan for newly created trading pairs.
        """
        try:
            url = f"{self.dexscreener_url}/pairs/{chain}"
            response = requests.get(url, timeout=10)
            data = response.json()
            
            new_pairs = []
            
            for pair in data.get('pairs', [])[:50]:
                created = pair.get('pairCreatedAt', 0)
                age_hours = (datetime.now().timestamp() * 1000 - created) / 3600000
                
                if age_hours < 24:  # Less than 24 hours old
                    liquidity = pair.get('liquidity', {}).get('usd', 0)
                    
                    if liquidity >= self.min_liquidity:
                        new_pairs.append({
                            'address': pair.get('pairAddress'),
                            'token': pair.get('baseToken', {}).get('symbol'),
                            'token_address': pair.get('baseToken', {}).get('address'),
                            'price': pair.get('priceUsd'),
                            'liquidity': liquidity,
                            'volume_24h': pair.get('volume', {}).get('h24', 0),
                            'price_change_24h': pair.get('priceChange', {}).get('h24', 0),
                            'age_hours': round(age_hours, 1),
                            'dex': pair.get('dexId'),
                            'chain': chain
                        })
            
            return sorted(new_pairs, key=lambda x: x['liquidity'], reverse=True)
            
        except Exception as e:
            return [{'error': str(e)}]
    
    def analyze_token(self, token_address: str, chain: str = 'ethereum') -> dict:
        """
        Analyze token for safety.
        """
        try:
            # Get token info from DexScreener
            url = f"{self.dexscreener_url}/tokens/{token_address}"
            response = requests.get(url, timeout=10)
            data = response.json()
            
            pairs = data.get('pairs', [])
            if not pairs:
                return {'safe': False, 'reason': 'No trading pairs found'}
            
            pair = pairs[0]
            
            # Safety checks
            checks = {
                'has_liquidity': pair.get('liquidity', {}).get('usd', 0) >= self.min_liquidity,
                'not_blacklisted': token_address not in self.blacklist,
                'has_volume': pair.get('volume', {}).get('h24', 0) > 1000,
                'price_stable': abs(pair.get('priceChange', {}).get('h1', 0)) < 50
            }
            
            passed = sum(checks.values())
            
            return {
                'token': pair.get('baseToken', {}).get('symbol'),
                'address': token_address,
                'safe': passed >= 3,
                'score': f"{passed}/4",
                'checks': checks,
                'liquidity': pair.get('liquidity', {}).get('usd', 0),
                'recommendation': 'SNIPE' if passed >= 3 else 'AVOID'
            }
            
        except Exception as e:
            return {'safe': False, 'error': str(e)}
    
    def check_honeypot(self, token_address: str, chain: str = 'ethereum') -> dict:
        """
        Check if token is a honeypot (can't sell).
        """
        try:
            # Use honeypot.is API
            url = f"https://api.honeypot.is/v2/IsHoneypot?address={token_address}&chainID=1"
            response = requests.get(url, timeout=10)
            data = response.json()
            
            is_honeypot = data.get('honeypotResult', {}).get('isHoneypot', True)
            buy_tax = data.get('simulationResult', {}).get('buyTax', 100)
            sell_tax = data.get('simulationResult', {}).get('sellTax', 100)
            
            return {
                'is_honeypot': is_honeypot,
                'buy_tax': buy_tax,
                'sell_tax': sell_tax,
                'safe': not is_honeypot and buy_tax <= self.max_buy_tax and sell_tax <= self.max_sell_tax,
                'warning': 'HONEYPOT DETECTED' if is_honeypot else None
            }
            
        except Exception as e:
            return {'is_honeypot': None, 'error': str(e), 'safe': False}
    
    def add_to_watchlist(self, token_address: str, target_price: float = None,
                         stop_loss: float = None):
        """
        Add token to snipe watchlist.
        """
        self.watchlist.append({
            'address': token_address,
            'target_price': target_price,
            'stop_loss': stop_loss,
            'added': datetime.now().isoformat()
        })
    
    def get_snipe_opportunities(self, chain: str = 'ethereum') -> List[dict]:
        """
        Get current snipe opportunities.
        """
        new_pairs = self.scan_new_pairs(chain)
        
        opportunities = []
        
        for pair in new_pairs:
            if 'error' in pair:
                continue
            
            # Quick safety check
            if pair['token_address'] in self.blacklist:
                continue
            
            # Check honeypot
            hp_check = self.check_honeypot(pair['token_address'], chain)
            
            if hp_check.get('safe'):
                opportunities.append({
                    **pair,
                    'honeypot_check': 'PASSED',
                    'buy_tax': hp_check.get('buy_tax', 'N/A'),
                    'sell_tax': hp_check.get('sell_tax', 'N/A')
                })
        
        return opportunities
    
    def execute_snipe(self, token_address: str, amount_eth: float,
                      slippage: float = 0.1) -> dict:
        """
        Execute snipe trade.
        """
        # This would require Web3 integration
        return {
            'status': 'PENDING',
            'token': token_address,
            'amount': amount_eth,
            'slippage': slippage,
            'note': 'Requires Web3 provider configuration',
            'setup': 'Add WEB3_PROVIDER_URL to .env'
        }
    
    def blacklist_token(self, token_address: str):
        """
        Add token to blacklist.
        """
        self.blacklist.add(token_address)
    
    def get_sniped_stats(self) -> dict:
        """
        Get statistics on sniped tokens.
        """
        if not self.sniped:
            return {'total_sniped': 0}
        
        profitable = sum(1 for s in self.sniped if s.get('pnl', 0) > 0)
        
        return {
            'total_sniped': len(self.sniped),
            'profitable': profitable,
            'win_rate': round(profitable / len(self.sniped) * 100, 1),
            'total_pnl': sum(s.get('pnl', 0) for s in self.sniped)
        }
    
    def get_trending_new_tokens(self) -> List[dict]:
        """
        Get trending new tokens across chains.
        """
        all_tokens = []
        
        for chain in ['ethereum', 'bsc', 'polygon', 'arbitrum']:
            tokens = self.scan_new_pairs(chain)
            all_tokens.extend(tokens[:5])
        
        return sorted(all_tokens, key=lambda x: x.get('volume_24h', 0), reverse=True)[:20]
