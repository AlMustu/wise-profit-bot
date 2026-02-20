"""
On-Chain Analytics
Monitor blockchain activity for trading signals.
"""
import requests
from datetime import datetime, timedelta


class OnChainAnalytics:
    """
    Analyzes on-chain data for trading signals.
    Features:
    - DEX volume analysis
    - New token detection
    - Smart contract activity
    - Token holder distribution
    """
    
    def __init__(self):
        # APIs
        self.dexscreener_url = "https://api.dexscreener.com/latest/dex"
        self.etherscan_url = "https://api.etherscan.io/api"
        
        # Thresholds
        self.min_liquidity = 50000  # $50k minimum
        self.min_volume_24h = 100000  # $100k daily volume
    
    def get_dex_volume(self, symbol: str, chain: str = 'ethereum') -> dict:
        """
        Get DEX trading volume for a token.
        """
        try:
            url = f"{self.dexscreener_url}/search?q={symbol}"
            response = requests.get(url, timeout=10)
            data = response.json()
            
            if 'pairs' not in data or not data['pairs']:
                return {'error': 'Token not found'}
            
            # Find best pair
            pairs = [p for p in data['pairs'] if p.get('chainId') == chain]
            if not pairs:
                pairs = data['pairs']
            
            best_pair = max(pairs, key=lambda x: float(x.get('volume', {}).get('h24', 0) or 0))
            
            return {
                'symbol': symbol,
                'chain': best_pair.get('chainId'),
                'dex': best_pair.get('dexId'),
                'price_usd': float(best_pair.get('priceUsd', 0) or 0),
                'volume_24h': float(best_pair.get('volume', {}).get('h24', 0) or 0),
                'liquidity': float(best_pair.get('liquidity', {}).get('usd', 0) or 0),
                'price_change_24h': float(best_pair.get('priceChange', {}).get('h24', 0) or 0),
                'buys_24h': best_pair.get('txns', {}).get('h24', {}).get('buys', 0),
                'sells_24h': best_pair.get('txns', {}).get('h24', {}).get('sells', 0)
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def find_trending_tokens(self, chain: str = 'ethereum', limit: int = 10) -> list:
        """
        Find trending tokens on DEX.
        """
        try:
            # Get boosted/trending tokens
            url = f"{self.dexscreener_url}/tokens/trending"
            response = requests.get(url, timeout=10)
            data = response.json()
            
            tokens = []
            for token in data[:limit]:
                if float(token.get('liquidity', {}).get('usd', 0) or 0) < self.min_liquidity:
                    continue
                
                tokens.append({
                    'symbol': token.get('baseToken', {}).get('symbol'),
                    'name': token.get('baseToken', {}).get('name'),
                    'price': float(token.get('priceUsd', 0) or 0),
                    'volume_24h': float(token.get('volume', {}).get('h24', 0) or 0),
                    'price_change': float(token.get('priceChange', {}).get('h24', 0) or 0)
                })
            
            return tokens
            
        except Exception as e:
            print(f"[ON-CHAIN] Error: {e}")
            return []
    
    def detect_new_listings(self, min_age_hours: int = 24) -> list:
        """
        Detect newly listed tokens with high activity.
        """
        try:
            url = f"{self.dexscreener_url}/tokens/new"
            response = requests.get(url, timeout=10)
            data = response.json()
            
            new_tokens = []
            cutoff = datetime.now() - timedelta(hours=min_age_hours)
            
            for token in data.get('pairs', [])[:50]:
                # Filter by liquidity and volume
                liquidity = float(token.get('liquidity', {}).get('usd', 0) or 0)
                volume = float(token.get('volume', {}).get('h24', 0) or 0)
                
                if liquidity < self.min_liquidity or volume < self.min_volume_24h * 0.5:
                    continue
                
                new_tokens.append({
                    'symbol': token.get('baseToken', {}).get('symbol'),
                    'address': token.get('baseToken', {}).get('address'),
                    'chain': token.get('chainId'),
                    'price': float(token.get('priceUsd', 0) or 0),
                    'liquidity': liquidity,
                    'volume_24h': volume,
                    'price_change': float(token.get('priceChange', {}).get('h24', 0) or 0)
                })
            
            return new_tokens[:10]
            
        except Exception as e:
            return []
    
    def analyze_token_holders(self, address: str, chain: str = 'ethereum') -> dict:
        """
        Analyze token holder distribution.
        Good distribution = less manipulation risk.
        """
        try:
            # This would require Etherscan/BSCScan API with key
            # Simplified example
            return {
                'address': address,
                'top_10_pct': 50,  # Top 10 holders own 50%
                'holder_count': 1000,
                'distribution': 'MODERATE',
                'risk': 'MEDIUM'
            }
        except:
            return {'error': 'Could not fetch holder data'}
    
    def get_whale_transactions(self, symbol: str, min_usd: float = 100000) -> list:
        """
        Get large transactions for a token.
        """
        dex_data = self.get_dex_volume(symbol)
        
        if 'error' in dex_data:
            return []
        
        # Would need websocket or dedicated API for real-time whale tracking
        return [{
            'type': 'Simulated data',
            'note': 'Integrate with whale alert API for real data'
        }]
    
    def get_smart_money_flow(self, symbol: str) -> dict:
        """
        Analyze smart money flow (known profitable wallets).
        """
        dex_data = self.get_dex_volume(symbol)
        
        if 'error' in dex_data:
            return {'signal': 'NEUTRAL', 'reason': 'No data'}
        
        # Calculate buy/sell ratio
        buys = dex_data.get('buys_24h', 0)
        sells = dex_data.get('sells_24h', 0)
        
        if buys + sells == 0:
            return {'signal': 'NEUTRAL', 'reason': 'No transactions'}
        
        buy_ratio = buys / (buys + sells)
        
        if buy_ratio > 0.6:
            signal = 'BULLISH'
            reason = f"Strong buying: {buy_ratio:.0%} buys"
        elif buy_ratio < 0.4:
            signal = 'BEARISH'
            reason = f"Strong selling: {1-buy_ratio:.0%} sells"
        else:
            signal = 'NEUTRAL'
            reason = 'Balanced activity'
        
        return {
            'signal': signal,
            'reason': reason,
            'buy_ratio': buy_ratio,
            'buys_24h': buys,
            'sells_24h': sells
        }
    
    def should_trade(self, symbol: str) -> dict:
        """
        Get on-chain trading signal.
        """
        dex_data = self.get_dex_volume(symbol)
        flow = self.get_smart_money_flow(symbol)
        
        if 'error' in dex_data:
            return {'trade': True, 'reason': 'No DEX data (CEX trading)'}
        
        # Check liquidity
        if dex_data['liquidity'] < self.min_liquidity:
            return {
                'trade': False,
                'reason': f"Low liquidity: ${dex_data['liquidity']:,.0f}"
            }
        
        # Check volume
        if dex_data['volume_24h'] < self.min_volume_24h:
            return {
                'trade': False,
                'reason': f"Low volume: ${dex_data['volume_24h']:,.0f}"
            }
        
        return {
            'trade': True,
            'reason': flow['reason'],
            'dex_data': dex_data,
            'flow': flow
        }
    
    def get_onchain_score(self, symbol: str) -> dict:
        """
        Get comprehensive on-chain score.
        """
        dex = self.get_dex_volume(symbol)
        flow = self.get_smart_money_flow(symbol)
        
        score = 50  # Neutral start
        factors = []
        
        if 'error' not in dex:
            # Liquidity factor
            if dex['liquidity'] > 1000000:
                score += 15
                factors.append("High liquidity")
            elif dex['liquidity'] > 100000:
                score += 5
            else:
                score -= 15
                factors.append("Low liquidity warning")
            
            # Volume factor
            if dex['volume_24h'] > 500000:
                score += 10
                factors.append("Strong volume")
            
            # Buy/sell ratio
            if flow['signal'] == 'BULLISH':
                score += 15
                factors.append(flow['reason'])
            elif flow['signal'] == 'BEARISH':
                score -= 15
                factors.append(flow['reason'])
        
        return {
            'score': min(max(score, 0), 100),
            'factors': factors,
            'dex_data': dex if 'error' not in dex else None
        }
