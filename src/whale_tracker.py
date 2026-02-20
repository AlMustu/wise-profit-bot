"""
Whale Wallet Tracker
Monitors large wallet movements and exchange flows.
"""
import requests
from datetime import datetime, timedelta


class WhaleTracker:
    """
    Tracks whale wallet activity and large transfers.
    """
    
    def __init__(self):
        # Whale Alert API (free tier)
        self.whale_alert_url = "https://api.whale-alert.io/v1/transactions"
        self.whale_alert_key = ""  # Add API key for full access
        
        # Minimum values to track (in USD)
        self.min_tx_value = 1000000  # $1M minimum
        
        # Exchange wallet patterns (known addresses)
        self.exchange_patterns = {
            'binance': ['bc1q', '3Kz', '1Ndc'],
            'coinbase': ['bc1qxy', '3Jx'],
            'kraken': ['bc1qv']
        }
    
    def get_recent_whale_txs(self, symbol: str = 'btc', hours: int = 24) -> list:
        """
        Get recent whale transactions.
        
        Note: This uses simulated data if API key not set.
        In production, integrate with Whale Alert or similar service.
        """
        try:
            # Calculate time range
            start_time = int((datetime.now() - timedelta(hours=hours)).timestamp())
            
            if self.whale_alert_key:
                params = {
                    'api_key': self.whale_alert_key,
                    'min_value': self.min_tx_value,
                    'start': start_time,
                    'cursor': 0
                }
                response = requests.get(self.whale_alert_url, params=params, timeout=10)
                data = response.json()
                
                if 'transactions' in data:
                    return self._parse_transactions(data['transactions'], symbol)
            
            # Fallback: Use Blockchair for BTC
            return self._get_blockchair_whales(symbol)
            
        except Exception as e:
            print(f"[WHALE] Error: {e}")
            return []
    
    def _get_blockchair_whales(self, symbol: str) -> list:
        """
        Get whale transactions from Blockchair API (free).
        """
        try:
            if symbol.upper() not in ['BTC', 'ETH']:
                return []
            
            chain = 'bitcoin' if symbol.upper() == 'BTC' else 'ethereum'
            url = f"https://api.blockchair.com/{chain}/transactions?a=sum(output_total)&q=output_total(100000000000..)&s=time(desc)&limit=10"
            
            response = requests.get(url, timeout=10)
            data = response.json()
            
            if 'data' not in data:
                return []
            
            
            data_content = data.get('data')
            if not data_content:
                return []
            
            transactions = []
            for tx in data_content:
                transactions.append({
                    'hash': tx.get('hash', ''),
                    'value_usd': tx.get('output_total', 0) / 100000000 * 40000,  # Approximate
                    'time': tx.get('time', ''),
                    'type': 'unknown'
                })
            
            return transactions
            
        except Exception as e:
            print(f"[WHALE] Blockchair error: {e}")
            return []
    
    def _parse_transactions(self, transactions: list, symbol: str) -> list:
        """
        Parse and filter transactions.
        """
        results = []
        
        for tx in transactions:
            if tx.get('symbol', '').lower() != symbol.lower():
                continue
            
            # Determine transaction type
            from_type = tx.get('from', {}).get('owner_type', 'unknown')
            to_type = tx.get('to', {}).get('owner_type', 'unknown')
            
            if from_type == 'exchange' and to_type == 'unknown':
                tx_type = 'exchange_outflow'  # Bullish - moving to cold storage
            elif from_type == 'unknown' and to_type == 'exchange':
                tx_type = 'exchange_inflow'   # Bearish - moving to sell
            else:
                tx_type = 'transfer'
            
            results.append({
                'hash': tx.get('hash', ''),
                'value_usd': tx.get('amount_usd', 0),
                'from': tx.get('from', {}).get('owner', 'unknown'),
                'to': tx.get('to', {}).get('owner', 'unknown'),
                'type': tx_type,
                'time': datetime.fromtimestamp(tx.get('timestamp', 0)).isoformat()
            })
        
        return results
    
    def analyze_flow(self, symbol: str = 'btc', hours: int = 24) -> dict:
        """
        Analyze net exchange flow (inflows vs outflows).
        
        Returns:
            dict: {
                'net_flow_usd': float (positive = inflow, negative = outflow),
                'inflows': float,
                'outflows': float,
                'signal': 'BUY' | 'SELL' | 'NEUTRAL',
                'whale_count': int
            }
        """
        transactions = self.get_recent_whale_txs(symbol, hours)
        
        inflows = 0
        outflows = 0
        
        for tx in transactions:
            if tx['type'] == 'exchange_inflow':
                inflows += tx['value_usd']
            elif tx['type'] == 'exchange_outflow':
                outflows += tx['value_usd']
        
        net_flow = inflows - outflows
        
        # Signal logic
        # Large outflows = accumulation = bullish
        # Large inflows = distribution = bearish
        if net_flow < -10000000:  # $10M+ net outflow
            signal = 'BUY'
            reason = f"Whales accumulating (${abs(net_flow):,.0f} net outflow)"
        elif net_flow > 10000000:  # $10M+ net inflow
            signal = 'SELL'
            reason = f"Whales distributing (${net_flow:,.0f} net inflow)"
        else:
            signal = 'NEUTRAL'
            reason = "Normal whale activity"
        
        return {
            'net_flow_usd': round(net_flow, 2),
            'inflows_usd': round(inflows, 2),
            'outflows_usd': round(outflows, 2),
            'signal': signal,
            'reason': reason,
            'whale_count': len(transactions),
            'period_hours': hours
        }
    
    def get_accumulation_score(self, symbol: str = 'btc') -> dict:
        """
        Calculate accumulation/distribution score based on whale activity.
        
        Score: -100 (heavy distribution) to +100 (heavy accumulation)
        """
        # Get flows for different timeframes
        flow_24h = self.analyze_flow(symbol, 24)
        flow_7d = self.analyze_flow(symbol, 168)  # 7 days
        
        # Weight recent activity more
        score = 0
        
        # 24h contribution (weight: 60%)
        if flow_24h['net_flow_usd'] < 0:
            score += min(abs(flow_24h['net_flow_usd']) / 10000000 * 60, 60)
        else:
            score -= min(flow_24h['net_flow_usd'] / 10000000 * 60, 60)
        
        # 7d contribution (weight: 40%)
        if flow_7d['net_flow_usd'] < 0:
            score += min(abs(flow_7d['net_flow_usd']) / 50000000 * 40, 40)
        else:
            score -= min(flow_7d['net_flow_usd'] / 50000000 * 40, 40)
        
        # Determine phase
        if score > 30:
            phase = 'ACCUMULATION'
        elif score < -30:
            phase = 'DISTRIBUTION'
        else:
            phase = 'NEUTRAL'
        
        return {
            'score': round(score, 1),
            'phase': phase,
            'flow_24h': flow_24h,
            'flow_7d': flow_7d
        }
    
    def should_trade(self, symbol: str, side: str) -> dict:
        """
        Check if whale activity supports the trade.
        """
        base = symbol.split('/')[0].lower()
        accumulation = self.get_accumulation_score(base)
        
        aligned = True
        reason = ""
        
        if side == 'BUY':
            if accumulation['phase'] == 'DISTRIBUTION':
                aligned = False
                reason = f"Whale distribution active (score: {accumulation['score']})"
            elif accumulation['phase'] == 'ACCUMULATION':
                reason = f"Whale accumulation supports buy (score: {accumulation['score']})"
        
        return {
            'aligned': aligned,
            'reason': reason,
            'accumulation': accumulation
        }
