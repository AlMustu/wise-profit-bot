"""
Time-Based Trading Rules
Optimal trading times and session-based strategies.
"""
from datetime import datetime, time, timedelta
import pytz
from typing import Dict, List


class TimeBasedRules:
    """
    Time-based trading rules and optimization.
    Features:
    - Best trading hours
    - Session-based strategies
    - Low liquidity avoidance
    """
    
    def __init__(self):
        # Trading sessions (UTC)
        self.sessions = {
            'ASIA': {'start': time(0, 0), 'end': time(8, 0), 'timezone': 'Asia/Tokyo'},
            'EUROPE': {'start': time(7, 0), 'end': time(16, 0), 'timezone': 'Europe/London'},
            'US': {'start': time(13, 0), 'end': time(22, 0), 'timezone': 'America/New_York'}
        }
        
        # Best hours per pair (UTC, based on historical analysis)
        self.best_hours: Dict[str, List[int]] = {
            'BTC/USDT': [8, 9, 13, 14, 15, 16],  # London/US open
            'ETH/USDT': [8, 9, 13, 14, 15, 16],
            'default': [8, 9, 13, 14, 15, 16]
        }
        
        # Avoid hours (low liquidity)
        self.avoid_hours = [3, 4, 5, 6]  # Asian night
        
        # Weekend settings
        self.reduce_on_weekend = True
        self.weekend_size_mult = 0.5
        
        # Holiday calendar
        self.holidays = []
    
    def get_current_session(self) -> dict:
        """
        Get current active trading session.
        """
        now = datetime.utcnow().time()
        
        active_sessions = []
        
        for session, times in self.sessions.items():
            start = times['start']
            end = times['end']
            
            if start <= now <= end:
                active_sessions.append(session)
        
        return {
            'current_time_utc': now.strftime('%H:%M'),
            'active_sessions': active_sessions,
            'overlap': len(active_sessions) > 1
        }
    
    def is_good_time(self, symbol: str = None) -> dict:
        """
        Check if current time is good for trading.
        """
        now = datetime.utcnow()
        hour = now.hour
        
        # Check weekend
        is_weekend = now.weekday() >= 5
        
        # Check avoid hours
        in_avoid_hours = hour in self.avoid_hours
        
        # Check best hours
        best = self.best_hours.get(symbol, self.best_hours['default'])
        in_best_hours = hour in best
        
        # Get sessions
        sessions = self.get_current_session()
        
        # Score
        if in_avoid_hours:
            score = 0.3
            recommendation = 'AVOID'
        elif is_weekend:
            score = 0.5
            recommendation = 'REDUCE_SIZE'
        elif in_best_hours:
            score = 1.0
            recommendation = 'OPTIMAL'
        elif sessions['overlap']:
            score = 0.9
            recommendation = 'GOOD'
        else:
            score = 0.7
            recommendation = 'OK'
        
        return {
            'hour_utc': hour,
            'is_weekend': is_weekend,
            'sessions': sessions['active_sessions'],
            'in_best_hours': in_best_hours,
            'score': score,
            'recommendation': recommendation,
            'size_multiplier': self._get_size_multiplier(score, is_weekend)
        }
    
    def _get_size_multiplier(self, score: float, is_weekend: bool) -> float:
        """
        Get position size multiplier based on time.
        """
        mult = score
        
        if is_weekend and self.reduce_on_weekend:
            mult *= self.weekend_size_mult
        
        return round(mult, 2)
    
    def get_next_optimal_time(self, symbol: str = None) -> dict:
        """
        Get next optimal trading time.
        """
        now = datetime.utcnow()
        best = self.best_hours.get(symbol, self.best_hours['default'])
        
        current_hour = now.hour
        
        # Find next best hour
        future_hours = [h for h in best if h > current_hour]
        
        if future_hours:
            next_hour = min(future_hours)
            wait_hours = next_hour - current_hour
        else:
            # Next day
            next_hour = min(best)
            wait_hours = 24 - current_hour + next_hour
        
        next_time = now.replace(hour=next_hour, minute=0, second=0)
        if next_hour <= current_hour:
            next_time += timedelta(days=1)
        
        return {
            'next_optimal_hour': next_hour,
            'wait_hours': wait_hours,
            'next_time_utc': next_time.strftime('%Y-%m-%d %H:%M')
        }
    
    def set_best_hours(self, symbol: str, hours: List[int]):
        """
        Set custom best hours for a symbol.
        """
        self.best_hours[symbol] = hours
    
    def add_holiday(self, date: str, name: str = None):
        """
        Add a holiday to avoid.
        """
        self.holidays.append({
            'date': date,
            'name': name or 'Holiday'
        })
    
    def is_holiday(self) -> bool:
        """
        Check if today is a holiday.
        """
        today = datetime.utcnow().strftime('%Y-%m-%d')
        return any(h['date'] == today for h in self.holidays)
    
    def get_session_strategy(self, session: str) -> dict:
        """
        Get recommended strategy for a session.
        """
        strategies = {
            'ASIA': {
                'volatility': 'LOW',
                'strategy': 'range_trading',
                'pairs': ['BTC/USDT', 'ETH/USDT'],
                'note': 'Lower volume, tighter ranges'
            },
            'EUROPE': {
                'volatility': 'MEDIUM',
                'strategy': 'trend_following',
                'pairs': ['BTC/USDT', 'ETH/USDT', 'EUR pairs'],
                'note': 'Good liquidity, trend continuation'
            },
            'US': {
                'volatility': 'HIGH',
                'strategy': 'breakout',
                'pairs': ['All major pairs'],
                'note': 'Highest volume, most movement'
            }
        }
        
        return strategies.get(session, strategies['US'])
    
    def get_time_summary(self) -> dict:
        """
        Get complete time analysis.
        """
        return {
            'current_time': datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC'),
            'session': self.get_current_session(),
            'is_good_time': self.is_good_time(),
            'is_holiday': self.is_holiday(),
            'is_weekend': datetime.utcnow().weekday() >= 5
        }
