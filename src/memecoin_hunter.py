"""
Memecoin Hunter
Early detection of potential memecoin plays.
"""
import requests
from datetime import datetime, timedelta
from typing import List


class MemecoinHunter:
    """
    Detect and analyze memecoin opportunities.
    Features:
    - New memecoin detection
    - Social buzz tracking
    - Risk assessment
    """
    
    def __init__(self, exchange=None):
        self.exchange = exchange
        
        # DexScreener API
        self.dexscreener_url = "https://api.dexscreener.com/latest/dex"
        
        # Settings
        self.min_liquidity = 10000
        self.max_age_hours = 24
        self.min_volume = 50000
        
        # Memecoin indicators
        self.meme_keywords = [
            'inu', 'doge', 'shib', 'pepe', 'wojak', 'chad', 'moon',
            'elon', 'floki', 'bonk', 'cat', 'dog', 'baby', 'safe',
            'rocket', 'gem', 'ai', 'gpt', 'trump', 'biden'
        ]
        
        # Watched memecoins
        self.watchlist: List[dict] = []
        
        # Trade history
        self.trades: List[dict] = []
    
    def scan_new_memecoins(self, chain: str = 'solana') -> List[dict]:
        """
        Scan for new memecoins.
        """
        try:
            url = f"{self.dexscreener_url}/pairs/{chain}"
            response = requests.get(url, timeout=10)
            data = response.json()
            
            memecoins = []
            
            for pair in data.get('pairs', [])[:100]:
                created = pair.get('pairCreatedAt', 0)
                age_hours = (datetime.now().timestamp() * 1000 - created) / 3600000
                
                if age_hours > self.max_age_hours:
                    continue
                
                name = pair.get('baseToken', {}).get('name', '').lower()
                symbol = pair.get('baseToken', {}).get('symbol', '').lower()
                
                # Check if memecoin
                is_meme = any(kw in name or kw in symbol for kw in self.meme_keywords)
                
                if not is_meme:
                    continue
                
                liquidity = pair.get('liquidity', {}).get('usd', 0)
                volume = pair.get('volume', {}).get('h24', 0)
                
                if liquidity < self.min_liquidity:
                    continue
                
                memecoins.append({
                    'symbol': pair.get('baseToken', {}).get('symbol'),
                    'name': pair.get('baseToken', {}).get('name'),
                    'address': pair.get('baseToken', {}).get('address'),
                    'price': pair.get('priceUsd'),
                    'liquidity': liquidity,
                    'volume_24h': volume,
                    'age_hours': round(age_hours, 1),
                    'price_change_24h': pair.get('priceChange', {}).get('h24', 0),
                    'chain': chain,
                    'dex': pair.get('dexId'),
                    'score': self._calculate_score(pair)
                })
            
            return sorted(memecoins, key=lambda x: x['score'], reverse=True)[:20]
            
        except Exception as e:
            return [{'error': str(e)}]
    
    def _calculate_score(self, pair: dict) -> float:
        """
        Calculate meme potential score (0-100).
        """
        score = 0
        
        # Volume score (max 30)
        volume = pair.get('volume', {}).get('h24', 0)
        score += min(volume / 10000, 30)
        
        # Liquidity score (max 20)
        liquidity = pair.get('liquidity', {}).get('usd', 0)
        score += min(liquidity / 5000, 20)
        
        # Recent gains (max 25)
        change = pair.get('priceChange', {}).get('h24', 0)
        if 10 < change < 500:  # Not too flat, not too pumped
            score += 25
        elif 0 < change <= 10:
            score += 15
        
        # Age score - newer is better (max 15)
        created = pair.get('pairCreatedAt', 0)
        age_hours = (datetime.now().timestamp() * 1000 - created) / 3600000
        if age_hours < 6:
            score += 15
        elif age_hours < 12:
            score += 10
        elif age_hours < 24:
            score += 5
        
        # Transaction count (max 10)
        txns = pair.get('txns', {}).get('h24', {})
        total_txns = txns.get('buys', 0) + txns.get('sells', 0)
        score += min(total_txns / 100, 10)
        
        return round(score, 1)
    
    def analyze_risk(self, token_address: str, chain: str = 'solana') -> dict:
        """
        Analyze risk factors for a memecoin.
        """
        try:
            url = f"{self.dexscreener_url}/tokens/{token_address}"
            response = requests.get(url, timeout=10)
            data = response.json()
            
            pairs = data.get('pairs', [])
            if not pairs:
                return {'risk': 'HIGH', 'reason': 'No trading data'}
            
            pair = pairs[0]
            
            risks = []
            score = 100
            
            # Check liquidity
            liq = pair.get('liquidity', {}).get('usd', 0)
            if liq < 10000:
                risks.append('Very low liquidity')
                score -= 30
            elif liq < 50000:
                risks.append('Low liquidity')
                score -= 15
            
            # Check holder concentration (simplified)
            if pair.get('txns', {}).get('h24', {}).get('buys', 0) < 50:
                risks.append('Low buyer count')
                score -= 20
            
            # Check age
            created = pair.get('pairCreatedAt', 0)
            age_hours = (datetime.now().timestamp() * 1000 - created) / 3600000
            if age_hours < 2:
                risks.append('Very new token')
                score -= 20
            
            # Determine risk level
            if score >= 70:
                risk_level = 'LOW'
            elif score >= 40:
                risk_level = 'MEDIUM'
            else:
                risk_level = 'HIGH'
            
            return {
                'risk': risk_level,
                'score': max(0, score),
                'issues': risks,
                'recommendation': 'TRADE' if risk_level != 'HIGH' else 'AVOID'
            }
            
        except Exception as e:
            return {'risk': 'UNKNOWN', 'error': str(e)}
    
    def add_to_watchlist(self, token: dict):
        """
        Add token to watchlist.
        """
        self.watchlist.append({
            **token,
            'added': datetime.now().isoformat()
        })
    
    def get_best_opportunities(self, chain: str = 'solana') -> List[dict]:
        """
        Get best memecoin opportunities.
        """
        memes = self.scan_new_memecoins(chain)
        
        opportunities = []
        for meme in memes:
            if 'error' in meme:
                continue
            
            if meme['score'] >= 50:
                opportunities.append({
                    **meme,
                    'recommendation': 'STRONG_BUY' if meme['score'] >= 70 else 'BUY'
                })
        
        return opportunities[:10]
    
    def scan_all_chains(self) -> List[dict]:
        """
        Scan all chains for memecoins.
        """
        all_memes = []
        
        for chain in ['solana', 'bsc', 'ethereum', 'base']:
            memes = self.scan_new_memecoins(chain)
            all_memes.extend([m for m in memes if 'error' not in m])
        
        return sorted(all_memes, key=lambda x: x['score'], reverse=True)[:20]
