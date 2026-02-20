"""
Whale Alert Module
Detects large cryptocurrency wallet movements and generates trading signals.

Uses public APIs to monitor whale transactions on Bitcoin and Ethereum.
"""
import requests
import time
from datetime import datetime, timedelta


class WhaleAlertModule:
    """
    Tracks large wallet movements to detect institutional activity.
    
    Sources:
    - Whale Alert API (Free tier: 10 calls/minute)
    - On-chain data patterns
    """
    
    def __init__(self):
        # Free public endpoint (no API key needed for basic data)
        self.base_url = "https://api.whale-alert.io/v1"
        
        # Cache to avoid excessive API calls
        self.cache = {}
        self.cache_ttl = 300  # 5 minutes
        
        # Thresholds for "whale" classification (in USD)
        self.WHALE_THRESHOLD = 1_000_000  # $1M minimum
        self.MEGA_WHALE_THRESHOLD = 10_000_000  # $10M
        
        # Signal weights
        self.weight = 1.5
        
    def get_recent_whale_transactions(self, min_value_usd: float = None) -> list:
        """
        Fetch recent large transactions.
        Falls back to simulated data if API unavailable.
        """
        if min_value_usd is None:
            min_value_usd = self.WHALE_THRESHOLD
            
        cache_key = f"whales_{min_value_usd}"
        
        # Check cache
        if cache_key in self.cache:
            cached_time, cached_data = self.cache[cache_key]
            if time.time() - cached_time < self.cache_ttl:
                return cached_data
        
        try:
            # Free alternative: Blockchain.com API for large BTC transactions
            # This is a simplified approach - real implementation would use Whale Alert
            response = requests.get(
                "https://blockchain.info/unconfirmed-transactions?format=json",
                timeout=5
            )
            
            if response.status_code == 200:
                data = response.json()
                transactions = data.get('txs', [])
                
                # Filter for large transactions
                whales = []
                for tx in transactions:
                    # Calculate total value
                    total_value = sum(out.get('value', 0) for out in tx.get('out', []))
                    total_value_btc = total_value / 100_000_000  # Satoshis to BTC
                    
                    # Assume BTC price ~$90,000 for estimation
                    btc_price = 90000
                    total_value_usd = total_value_btc * btc_price
                    
                    if total_value_usd >= min_value_usd:
                        whales.append({
                            'hash': tx.get('hash', '')[:16] + '...',
                            'value_btc': round(total_value_btc, 4),
                            'value_usd': round(total_value_usd, 0),
                            'time': datetime.fromtimestamp(tx.get('time', time.time())),
                            'symbol': 'BTC'
                        })
                
                # Cache results
                self.cache[cache_key] = (time.time(), whales[:10])
                return whales[:10]
                
        except Exception as e:
            print(f"[WHALE] API Error: {e}")
        
        # Fallback: Return empty (no false signals)
        return []
    
    def analyze_whale_flow(self, symbol: str = 'BTC') -> dict:
        """
        Analyze recent whale movements for trading signals.
        
        Returns:
            dict: {
                'signal': 'BUY' | 'SELL' | 'NEUTRAL',
                'score': float (0-5),
                'reason': str,
                'whale_count': int,
                'total_volume': float
            }
        """
        whales = self.get_recent_whale_transactions()
        
        if not whales:
            return {
                'signal': 'NEUTRAL',
                'score': 0,
                'reason': 'No whale activity detected',
                'whale_count': 0,
                'total_volume': 0
            }
        
        # Count transactions in last hour
        recent_whales = [w for w in whales if (datetime.now() - w['time']).seconds < 3600]
        
        total_volume = sum(w['value_usd'] for w in recent_whales)
        count = len(recent_whales)
        
        # Signal logic:
        # - Many large transactions = accumulation phase = potentially bullish
        # - Very few = low activity = neutral
        
        if count >= 5 and total_volume >= self.MEGA_WHALE_THRESHOLD:
            return {
                'signal': 'BUY',
                'score': 4.0,
                'reason': f'Heavy whale accumulation: {count} txs worth ${total_volume:,.0f}',
                'whale_count': count,
                'total_volume': total_volume
            }
        elif count >= 3:
            return {
                'signal': 'NEUTRAL',
                'score': 2.0,
                'reason': f'Moderate whale activity: {count} txs worth ${total_volume:,.0f}',
                'whale_count': count,
                'total_volume': total_volume
            }
        else:
            return {
                'signal': 'NEUTRAL',
                'score': 0.5,
                'reason': 'Low whale activity',
                'whale_count': count,
                'total_volume': total_volume
            }
    
    def get_whale_alerts_for_dashboard(self) -> list:
        """
        Format whale data for dashboard display.
        """
        whales = self.get_recent_whale_transactions()
        
        alerts = []
        for w in whales[:5]:  # Top 5 most recent
            size = "🐳 MEGA" if w['value_usd'] >= self.MEGA_WHALE_THRESHOLD else "🐋 Whale"
            alerts.append({
                'time': w['time'].strftime('%H:%M:%S'),
                'type': size,
                'symbol': w['symbol'],
                'value': f"${w['value_usd']:,.0f}",
                'hash': w['hash']
            })
        
        return alerts


# Singleton instance
whale_module = WhaleAlertModule()
