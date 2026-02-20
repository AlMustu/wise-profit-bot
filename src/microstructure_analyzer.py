"""
Market Microstructure Analysis
Detects market manipulation, spoofing, and iceberg orders.
"""
import numpy as np
from datetime import datetime


class MicrostructureAnalyzer:
    """
    Analyzes market microstructure for manipulation detection.
    Features:
    - Spoofing detection
    - Iceberg order detection
    - Market maker activity
    - Order imbalance analysis
    """
    
    def __init__(self, exchange):
        self.exchange = exchange
        
        # Detection thresholds
        self.spoof_cancel_ratio = 0.8    # 80% cancel rate = suspicious
        self.iceberg_repeat_threshold = 5  # Same size appearing 5+ times
        self.imbalance_threshold = 0.7   # 70% one-sided = imbalance
    
    def detect_spoofing(self, symbol: str) -> dict:
        """
        Detect potential spoofing (large orders that disappear).
        
        Spoofing indicators:
        1. Large orders placed then quickly cancelled
        2. Orders that move with price but never execute
        """
        try:
            # Get order book snapshots
            ob1 = self.exchange.exchange.fetch_order_book(symbol, limit=20)
            
            # Wait and check again (in production, use websocket)
            import time
            time.sleep(1)
            
            ob2 = self.exchange.exchange.fetch_order_book(symbol, limit=20)
            
            # Compare order books
            bids1 = {b[0]: b[1] for b in ob1['bids']}
            bids2 = {b[0]: b[1] for b in ob2['bids']}
            
            asks1 = {a[0]: a[1] for a in ob1['asks']}
            asks2 = {a[0]: a[1] for a in ob2['asks']}
            
            # Count disappeared orders
            disappeared_bid_vol = sum(
                bids1[p] for p in bids1 if p not in bids2 or bids2[p] < bids1[p] * 0.5
            )
            disappeared_ask_vol = sum(
                asks1[p] for p in asks1 if p not in asks2 or asks2[p] < asks1[p] * 0.5
            )
            
            total_vol1 = sum(b[1] for b in ob1['bids']) + sum(a[1] for a in ob1['asks'])
            
            disappear_ratio = (disappeared_bid_vol + disappeared_ask_vol) / total_vol1 if total_vol1 > 0 else 0
            
            spoofing_detected = disappear_ratio > 0.3  # 30% disappeared
            
            return {
                'spoofing_detected': spoofing_detected,
                'disappear_ratio': round(disappear_ratio, 3),
                'disappeared_bid_vol': disappeared_bid_vol,
                'disappeared_ask_vol': disappeared_ask_vol,
                'warning': 'Potential spoofing detected' if spoofing_detected else 'Normal activity'
            }
            
        except Exception as e:
            return {'spoofing_detected': False, 'error': str(e)}
    
    def detect_iceberg_orders(self, symbol: str) -> dict:
        """
        Detect iceberg orders (large orders hidden as smaller ones).
        
        Indicators:
        1. Same exact size appearing repeatedly at same level
        2. Order replenishes immediately after fill
        """
        try:
            ob = self.exchange.exchange.fetch_order_book(symbol, limit=50)
            
            # Count repeated sizes
            bid_sizes = [b[1] for b in ob['bids']]
            ask_sizes = [a[1] for a in ob['asks']]
            
            from collections import Counter
            bid_counts = Counter(bid_sizes)
            ask_counts = Counter(ask_sizes)
            
            # Find suspiciously repeated sizes
            iceberg_bids = [size for size, count in bid_counts.items() 
                          if count >= self.iceberg_repeat_threshold]
            iceberg_asks = [size for size, count in ask_counts.items() 
                          if count >= self.iceberg_repeat_threshold]
            
            iceberg_detected = len(iceberg_bids) > 0 or len(iceberg_asks) > 0
            
            return {
                'iceberg_detected': iceberg_detected,
                'iceberg_bid_sizes': iceberg_bids,
                'iceberg_ask_sizes': iceberg_asks,
                'interpretation': 'Large hidden buyer' if iceberg_bids else 'Large hidden seller' if iceberg_asks else 'No iceberg'
            }
            
        except Exception as e:
            return {'iceberg_detected': False, 'error': str(e)}
    
    def analyze_trade_flow(self, symbol: str) -> dict:
        """
        Analyze recent trade flow for market maker activity.
        """
        try:
            # Get recent trades
            trades = self.exchange.exchange.fetch_trades(symbol, limit=100)
            
            if not trades:
                return {'error': 'No trades'}
            
            buy_volume = 0
            sell_volume = 0
            
            for trade in trades:
                if trade['side'] == 'buy':
                    buy_volume += trade['amount']
                else:
                    sell_volume += trade['amount']
            
            total = buy_volume + sell_volume
            buy_ratio = buy_volume / total if total > 0 else 0.5
            
            # Detect one-sided flow
            if buy_ratio > self.imbalance_threshold:
                imbalance = 'HEAVY_BUYING'
            elif buy_ratio < (1 - self.imbalance_threshold):
                imbalance = 'HEAVY_SELLING'
            else:
                imbalance = 'BALANCED'
            
            # Identify potential MM activity (tight spread filling)
            spreads = []
            for i in range(1, len(trades)):
                spread = abs(trades[i]['price'] - trades[i-1]['price'])
                spreads.append(spread)
            
            avg_spread = np.mean(spreads) if spreads else 0
            mm_activity = avg_spread < trades[-1]['price'] * 0.0001  # < 0.01% spread
            
            return {
                'buy_volume': round(buy_volume, 4),
                'sell_volume': round(sell_volume, 4),
                'buy_ratio': round(buy_ratio, 3),
                'imbalance': imbalance,
                'market_maker_active': mm_activity,
                'signal': 'BUY' if imbalance == 'HEAVY_BUYING' else 'SELL' if imbalance == 'HEAVY_SELLING' else 'NEUTRAL'
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def detect_wash_trading(self, symbol: str) -> dict:
        """
        Detect potential wash trading (fake volume).
        
        Indicators:
        1. Same size trades back and forth
        2. Trades at exact same price repeatedly
        3. Volume spikes without price movement
        """
        try:
            trades = self.exchange.exchange.fetch_trades(symbol, limit=100)
            
            if len(trades) < 20:
                return {'wash_trading': False, 'reason': 'Insufficient data'}
            
            # Check for same-size back-and-forth
            sizes = [t['amount'] for t in trades]
            from collections import Counter
            size_counts = Counter(sizes)
            
            repeated_sizes = sum(1 for s, c in size_counts.items() if c >= 10)
            
            # Check price movement vs volume
            price_change = abs(trades[-1]['price'] - trades[0]['price']) / trades[0]['price']
            total_volume = sum(t['amount'] for t in trades)
            
            # Low price change with high repeat = suspicious
            suspicious = repeated_sizes >= 3 and price_change < 0.001
            
            return {
                'wash_trading': suspicious,
                'repeated_size_count': repeated_sizes,
                'price_change_pct': round(price_change * 100, 4),
                'warning': 'Possible wash trading' if suspicious else 'Normal'
            }
            
        except Exception as e:
            return {'wash_trading': False, 'error': str(e)}
    
    def get_microstructure_score(self, symbol: str) -> dict:
        """
        Get overall microstructure health score.
        Higher = cleaner market, safer to trade.
        """
        score = 100
        warnings = []
        
        # Check spoofing
        spoof = self.detect_spoofing(symbol)
        if spoof.get('spoofing_detected'):
            score -= 30
            warnings.append("Spoofing detected")
        
        # Check iceberg
        iceberg = self.detect_iceberg_orders(symbol)
        if iceberg.get('iceberg_detected'):
            score -= 10  # Icebergs aren't necessarily bad
            warnings.append("Iceberg orders present")
        
        # Check wash trading
        wash = self.detect_wash_trading(symbol)
        if wash.get('wash_trading'):
            score -= 40
            warnings.append("Possible wash trading")
        
        # Check trade flow
        flow = self.analyze_trade_flow(symbol)
        if flow.get('imbalance') in ['HEAVY_BUYING', 'HEAVY_SELLING']:
            score -= 10
            warnings.append(f"Order imbalance: {flow['imbalance']}")
        
        if score >= 80:
            grade = 'A'
        elif score >= 60:
            grade = 'B'
        elif score >= 40:
            grade = 'C'
        else:
            grade = 'F'
        
        return {
            'score': max(0, score),
            'grade': grade,
            'warnings': warnings,
            'safe_to_trade': score >= 50
        }
