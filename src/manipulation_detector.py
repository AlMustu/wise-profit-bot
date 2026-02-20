"""
Market Manipulation Detection
Detect pump & dumps, wash trading, and market manipulation.
"""
import numpy as np
from datetime import datetime, timedelta
from typing import List


class ManipulationDetector:
    """
    Detect market manipulation patterns.
    Features:
    - Pump and dump detection
    - Wash trading detection
    - Coordinated buying detection
    - Fake volume identification
    """
    
    def __init__(self, exchange=None):
        self.exchange = exchange
        
        # Detection thresholds
        self.pump_threshold = 0.15      # 15% spike = potential pump
        self.dump_threshold = 0.10      # 10% drop after pump = dump
        self.volume_spike_mult = 5      # 5x normal volume = suspicious
        self.wash_trade_ratio = 0.3     # 30% same-size trades = wash
        
        # Detected events
        self.detected_events: List[dict] = []
        
        # Watchlist
        self.suspicious_tokens: set = set()
    
    def detect_pump_and_dump(self, symbol: str, hours: int = 24) -> dict:
        """
        Detect pump and dump pattern.
        """
        try:
            df = self.exchange.fetch_ohlcv(symbol, '1h', hours)
            
            if len(df) < 10:
                return {'detected': False, 'reason': 'Insufficient data'}
            
            # Find largest price spike
            df['returns'] = df['close'].pct_change()
            max_spike = df['returns'].max()
            spike_idx = df['returns'].idxmax()
            
            # Check if there was a dump after
            if spike_idx < len(df) - 1:
                post_spike = df.loc[spike_idx:, 'close']
                if len(post_spike) > 1:
                    dump = (post_spike.iloc[0] - post_spike.min()) / post_spike.iloc[0]
                else:
                    dump = 0
            else:
                dump = 0
            
            is_pump_dump = max_spike >= self.pump_threshold and dump >= self.dump_threshold
            
            if is_pump_dump:
                event = {
                    'type': 'PUMP_AND_DUMP',
                    'symbol': symbol,
                    'pump_pct': round(max_spike * 100, 2),
                    'dump_pct': round(dump * 100, 2),
                    'detected_at': datetime.now().isoformat()
                }
                self.detected_events.append(event)
                self.suspicious_tokens.add(symbol)
            
            return {
                'detected': is_pump_dump,
                'max_spike_pct': round(max_spike * 100, 2),
                'subsequent_dump_pct': round(dump * 100, 2),
                'recommendation': 'AVOID' if is_pump_dump else 'OK'
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def detect_wash_trading(self, symbol: str) -> dict:
        """
        Detect wash trading (fake volume).
        """
        try:
            # Get recent trades
            trades = self.exchange.exchange.fetch_trades(symbol, limit=100)
            
            if len(trades) < 20:
                return {'detected': False, 'reason': 'Insufficient trades'}
            
            # Look for same-size trades (indicator of wash trading)
            amounts = [t['amount'] for t in trades]
            unique_amounts = len(set(amounts))
            
            # Repetition ratio
            repetition_ratio = 1 - (unique_amounts / len(amounts))
            
            # Look for rapid back-and-forth trades
            buy_sell_alternation = 0
            for i in range(1, len(trades)):
                if trades[i]['side'] != trades[i-1]['side']:
                    buy_sell_alternation += 1
            
            alternation_ratio = buy_sell_alternation / (len(trades) - 1)
            
            is_wash = repetition_ratio > self.wash_trade_ratio or alternation_ratio > 0.8
            
            if is_wash:
                self.suspicious_tokens.add(symbol)
            
            return {
                'detected': is_wash,
                'repetition_ratio': round(repetition_ratio, 2),
                'alternation_ratio': round(alternation_ratio, 2),
                'recommendation': 'AVOID - Fake volume suspected' if is_wash else 'OK'
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def detect_volume_anomaly(self, symbol: str) -> dict:
        """
        Detect abnormal volume spikes.
        """
        try:
            df = self.exchange.fetch_ohlcv(symbol, '1h', 168)  # 1 week
            
            if len(df) < 48:
                return {'detected': False}
            
            # Calculate volume baseline
            avg_volume = df['volume'].mean()
            std_volume = df['volume'].std()
            current_volume = df['volume'].iloc[-1]
            
            # Z-score
            z_score = (current_volume - avg_volume) / std_volume if std_volume > 0 else 0
            
            is_anomaly = z_score > 3  # More than 3 standard deviations
            
            return {
                'detected': is_anomaly,
                'current_volume': current_volume,
                'avg_volume': round(avg_volume, 2),
                'z_score': round(z_score, 2),
                'spike_multiple': round(current_volume / avg_volume, 1) if avg_volume > 0 else 0,
                'recommendation': 'CAUTION - Abnormal volume' if is_anomaly else 'NORMAL'
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def detect_coordinated_buying(self, symbol: str) -> dict:
        """
        Detect coordinated/bot buying patterns.
        """
        try:
            trades = self.exchange.exchange.fetch_trades(symbol, limit=200)
            
            if len(trades) < 50:
                return {'detected': False}
            
            # Check for trades at regular intervals
            timestamps = [t['timestamp'] for t in trades]
            intervals = np.diff(timestamps)
            
            # Check for consistent intervals (bot behavior)
            interval_variance = np.var(intervals)
            avg_interval = np.mean(intervals)
            
            # Very low variance = possible bot
            coefficient_of_variation = np.std(intervals) / avg_interval if avg_interval > 0 else 1
            
            is_coordinated = coefficient_of_variation < 0.3 and avg_interval < 5000  # < 5 seconds
            
            # Check for same-amount buys
            buy_amounts = [t['amount'] for t in trades if t['side'] == 'buy']
            unique_buy_amounts = len(set(buy_amounts))
            buy_repetition = 1 - (unique_buy_amounts / len(buy_amounts)) if buy_amounts else 0
            
            return {
                'detected': is_coordinated or buy_repetition > 0.5,
                'interval_consistency': round(1 - coefficient_of_variation, 2),
                'buy_pattern_repetition': round(buy_repetition, 2),
                'avg_interval_ms': round(avg_interval, 0),
                'recommendation': 'CAUTION - Bot activity suspected' if is_coordinated else 'OK'
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def full_scan(self, symbol: str) -> dict:
        """
        Run all manipulation detection checks.
        """
        results = {
            'symbol': symbol,
            'timestamp': datetime.now().isoformat(),
            'checks': {}
        }
        
        # Run all checks
        results['checks']['pump_dump'] = self.detect_pump_and_dump(symbol)
        results['checks']['wash_trading'] = self.detect_wash_trading(symbol)
        results['checks']['volume_anomaly'] = self.detect_volume_anomaly(symbol)
        results['checks']['coordinated_buying'] = self.detect_coordinated_buying(symbol)
        
        # Overall assessment
        detections = sum(1 for c in results['checks'].values() if c.get('detected'))
        
        if detections >= 2:
            results['risk_level'] = 'HIGH'
            results['recommendation'] = 'AVOID TRADING'
        elif detections == 1:
            results['risk_level'] = 'MEDIUM'
            results['recommendation'] = 'PROCEED WITH CAUTION'
        else:
            results['risk_level'] = 'LOW'
            results['recommendation'] = 'OK TO TRADE'
        
        return results
    
    def should_trade(self, symbol: str) -> dict:
        """
        Quick check if safe to trade.
        """
        if symbol in self.suspicious_tokens:
            return {
                'safe': False,
                'reason': 'Previously flagged for manipulation'
            }
        
        scan = self.full_scan(symbol)
        
        return {
            'safe': scan['risk_level'] == 'LOW',
            'risk_level': scan['risk_level'],
            'recommendation': scan['recommendation']
        }
    
    def get_suspicious_tokens(self) -> List[str]:
        """
        Get list of suspicious tokens.
        """
        return list(self.suspicious_tokens)
    
    def clear_suspicious(self, symbol: str):
        """
        Remove token from suspicious list.
        """
        self.suspicious_tokens.discard(symbol)
    
    def get_recent_events(self, hours: int = 24) -> List[dict]:
        """
        Get recently detected manipulation events.
        """
        cutoff = datetime.now() - timedelta(hours=hours)
        return [
            e for e in self.detected_events
            if datetime.fromisoformat(e['detected_at']) > cutoff
        ]
