"""
Fear & Greed Index Trading
Trade based on market sentiment extremes.
"""
import requests
from datetime import datetime
from typing import List


class FearGreedTrader:
    """
    Trade based on Fear & Greed Index.
    Features:
    - Index monitoring
    - Extreme detection
    - Contrarian signals
    """
    
    def __init__(self, exchange=None):
        self.exchange = exchange
        
        # API endpoint
        self.api_url = "https://api.alternative.me/fng/"
        
        # Thresholds
        self.extreme_fear = 20
        self.fear = 40
        self.greed = 60
        self.extreme_greed = 80
        
        # Position sizing based on index
        self.base_position = 100  # USD
        
        # History
        self.signals: List[dict] = []
    
    def get_current_index(self) -> dict:
        """
        Get current Fear & Greed Index.
        """
        try:
            response = requests.get(self.api_url, timeout=10)
            data = response.json()
            
            if data.get('data'):
                current = data['data'][0]
                
                return {
                    'value': int(current['value']),
                    'classification': current['value_classification'],
                    'timestamp': datetime.fromtimestamp(int(current['timestamp'])).isoformat(),
                    'signal': self._get_signal(int(current['value']))
                }
            
            return {'error': 'No data received'}
            
        except Exception as e:
            return {'error': str(e)}
    
    def get_historical(self, days: int = 30) -> List[dict]:
        """
        Get historical Fear & Greed data.
        """
        try:
            response = requests.get(f"{self.api_url}?limit={days}", timeout=10)
            data = response.json()
            
            history = []
            for item in data.get('data', []):
                history.append({
                    'value': int(item['value']),
                    'classification': item['value_classification'],
                    'date': datetime.fromtimestamp(int(item['timestamp'])).strftime('%Y-%m-%d')
                })
            
            return history
            
        except Exception as e:
            return [{'error': str(e)}]
    
    def _get_signal(self, value: int) -> dict:
        """
        Get trading signal from index value.
        """
        if value <= self.extreme_fear:
            return {
                'action': 'STRONG_BUY',
                'reason': 'Extreme Fear - Contrarian buy',
                'position_mult': 2.0
            }
        elif value <= self.fear:
            return {
                'action': 'BUY',
                'reason': 'Fear - Accumulate',
                'position_mult': 1.5
            }
        elif value >= self.extreme_greed:
            return {
                'action': 'STRONG_SELL',
                'reason': 'Extreme Greed - Take profits',
                'position_mult': 0.5
            }
        elif value >= self.greed:
            return {
                'action': 'SELL',
                'reason': 'Greed - Reduce exposure',
                'position_mult': 0.7
            }
        else:
            return {
                'action': 'HOLD',
                'reason': 'Neutral sentiment',
                'position_mult': 1.0
            }
    
    def get_position_adjustment(self) -> dict:
        """
        Get position size adjustment based on index.
        """
        current = self.get_current_index()
        
        if 'error' in current:
            return {'multiplier': 1.0, 'error': current['error']}
        
        signal = current['signal']
        
        return {
            'index_value': current['value'],
            'classification': current['classification'],
            'action': signal['action'],
            'position_multiplier': signal['position_mult'],
            'reason': signal['reason']
        }
    
    def should_buy(self) -> dict:
        """
        Check if index suggests buying.
        """
        current = self.get_current_index()
        
        if 'error' in current:
            return {'should_buy': False, 'error': current['error']}
        
        value = current['value']
        
        return {
            'should_buy': value <= self.fear,
            'is_extreme': value <= self.extreme_fear,
            'value': value,
            'strength': 'STRONG' if value <= self.extreme_fear else 'MODERATE' if value <= self.fear else 'WEAK'
        }
    
    def should_sell(self) -> dict:
        """
        Check if index suggests selling.
        """
        current = self.get_current_index()
        
        if 'error' in current:
            return {'should_sell': False, 'error': current['error']}
        
        value = current['value']
        
        return {
            'should_sell': value >= self.greed,
            'is_extreme': value >= self.extreme_greed,
            'value': value,
            'strength': 'STRONG' if value >= self.extreme_greed else 'MODERATE' if value >= self.greed else 'WEAK'
        }
    
    def get_trend(self, days: int = 7) -> dict:
        """
        Get trend in Fear & Greed Index.
        """
        history = self.get_historical(days)
        
        if not history or 'error' in history[0]:
            return {'error': 'Could not fetch history'}
        
        values = [h['value'] for h in history if 'value' in h]
        
        if len(values) < 2:
            return {'trend': 'UNKNOWN'}
        
        # Compare first half to second half
        mid = len(values) // 2
        first_avg = sum(values[:mid]) / mid
        second_avg = sum(values[mid:]) / len(values[mid:])
        
        change = second_avg - first_avg
        
        if change > 10:
            trend = 'RISING_GREED'
        elif change < -10:
            trend = 'RISING_FEAR'
        else:
            trend = 'STABLE'
        
        return {
            'trend': trend,
            'change': round(change, 1),
            'current': values[0] if values else None,
            'week_ago': values[-1] if values else None
        }
    
    def execute_contrarian(self, symbol: str) -> dict:
        """
        Execute contrarian trade based on index.
        """
        current = self.get_current_index()
        
        if 'error' in current:
            return current
        
        signal = current['signal']
        
        if signal['action'] in ['STRONG_BUY', 'BUY']:
            try:
                amount = self.base_position * signal['position_mult']
                ticker = self.exchange.exchange.fetch_ticker(symbol)
                qty = amount / ticker['last']
                
                order = self.exchange.exchange.create_market_order(symbol, 'buy', qty)
                
                return {
                    'action': 'BUY',
                    'symbol': symbol,
                    'amount_usd': amount,
                    'reason': signal['reason'],
                    'fear_greed': current['value']
                }
            except Exception as e:
                return {'error': str(e)}
        
        elif signal['action'] in ['STRONG_SELL', 'SELL']:
            return {
                'action': 'REDUCE_EXPOSURE',
                'reason': signal['reason'],
                'fear_greed': current['value'],
                'note': 'Take profits or reduce positions'
            }
        
        return {'action': 'HOLD', 'fear_greed': current['value']}
