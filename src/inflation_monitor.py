"""
Inflation Monitor
Track CPI/PPI releases and trade based on inflation data.
"""
import requests
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass


@dataclass
class InflationRelease:
    date: datetime
    indicator: str  # CPI, PPI, PCE
    actual: float
    expected: float
    previous: float
    
    @property
    def surprise(self) -> float:
        return self.actual - self.expected
    
    @property
    def is_hot(self) -> bool:
        return self.surprise > 0.1
    
    @property
    def is_cool(self) -> bool:
        return self.surprise < -0.1


class InflationMonitor:
    """
    Monitors inflation data releases for trading signals.
    Features:
    - CPI/PPI/PCE calendar tracking
    - Surprise analysis for market impact
    - Trend analysis (inflation trajectory)
    - Pre-release trading strategies
    """
    
    def __init__(self):
        # Current inflation data (update with real data)
        self.current_data = {
            'cpi_yoy': 3.4,      # Year-over-year CPI
            'cpi_mom': 0.3,      # Month-over-month CPI
            'core_cpi': 3.9,     # Core CPI (ex food/energy)
            'ppi_yoy': 2.2,      # Producer Price Index
            'pce_yoy': 2.8,      # PCE (Fed's preferred)
        }
        
        # Release schedule (example dates)
        self.release_schedule = [
            {'date': datetime(2024, 1, 11), 'indicator': 'CPI'},
            {'date': datetime(2024, 1, 12), 'indicator': 'PPI'},
            {'date': datetime(2024, 1, 26), 'indicator': 'PCE'},
            {'date': datetime(2024, 2, 13), 'indicator': 'CPI'},
            {'date': datetime(2024, 2, 16), 'indicator': 'PPI'},
            # Add more dates...
        ]
        
        # Historical releases for trend analysis
        self.history: List[InflationRelease] = []
        
        # Thresholds
        self.hot_threshold = 0.2    # 0.2% above expected = hot
        self.cool_threshold = -0.2  # 0.2% below expected = cool
    
    def get_next_release(self) -> Dict:
        """
        Get the next inflation data release.
        """
        now = datetime.now()
        
        for release in self.release_schedule:
            if release['date'] > now:
                days_until = (release['date'] - now).days
                
                return {
                    'date': release['date'].strftime('%Y-%m-%d'),
                    'indicator': release['indicator'],
                    'days_until': days_until,
                    'is_imminent': days_until <= 1,
                    'expected_impact': self._get_expected_impact(release['indicator'])
                }
        
        return {'error': 'Schedule needs update'}
    
    def _get_expected_impact(self, indicator: str) -> str:
        """
        Get expected market impact of an indicator.
        """
        impacts = {
            'CPI': 'HIGH',   # CPI is most watched
            'PPI': 'MEDIUM',
            'PCE': 'HIGH',   # Fed's preferred measure
        }
        return impacts.get(indicator, 'MEDIUM')
    
    def analyze_release(self, actual: float, expected: float, 
                        indicator: str = 'CPI') -> Dict:
        """
        Analyze an inflation release and generate trading signal.
        """
        surprise = actual - expected
        surprise_pct = (surprise / expected) * 100 if expected else 0
        
        if surprise > self.hot_threshold:
            reading = 'HOT'
            btc_impact = 'BEARISH'
            reason = 'Higher inflation = more Fed tightening expected'
            action = 'REDUCE_RISK'
        elif surprise < self.cool_threshold:
            reading = 'COOL'
            btc_impact = 'BULLISH'
            reason = 'Lower inflation = Fed may ease sooner'
            action = 'INCREASE_RISK'
        else:
            reading = 'INLINE'
            btc_impact = 'NEUTRAL'
            reason = 'No surprise - market already priced this in'
            action = 'MAINTAIN'
        
        # Record to history
        self.history.append(InflationRelease(
            date=datetime.now(),
            indicator=indicator,
            actual=actual,
            expected=expected,
            previous=self.current_data.get(f'{indicator.lower()}_yoy', 0)
        ))
        
        return {
            'indicator': indicator,
            'actual': actual,
            'expected': expected,
            'surprise': round(surprise, 2),
            'surprise_pct': round(surprise_pct, 2),
            'reading': reading,
            'btc_impact': btc_impact,
            'reason': reason,
            'action': action,
            'volatility_expected': 'HIGH' if abs(surprise) > 0.3 else 'MODERATE'
        }
    
    def get_trend(self) -> Dict:
        """
        Analyze inflation trend (rising, falling, stable).
        """
        cpi = self.current_data.get('cpi_yoy', 0)
        core = self.current_data.get('core_cpi', 0)
        
        # Determine trend based on level and direction
        if cpi > 4.0:
            level = 'HIGH'
        elif cpi > 2.5:
            level = 'ELEVATED'
        elif cpi > 2.0:
            level = 'TARGET'
        else:
            level = 'LOW'
        
        # Direction (would compare to previous months in production)
        # Using mock logic here
        if cpi > core:
            direction = 'ACCELERATING'
        elif cpi < core:
            direction = 'DECELERATING'
        else:
            direction = 'STABLE'
        
        return {
            'current_cpi': cpi,
            'core_cpi': core,
            'level': level,
            'direction': direction,
            'fed_target': 2.0,
            'gap_to_target': round(cpi - 2.0, 2),
            'btc_outlook': 'BULLISH' if direction == 'DECELERATING' else 'NEUTRAL'
        }
    
    def get_pre_release_strategy(self) -> Dict:
        """
        Get trading strategy for days before inflation release.
        """
        next_release = self.get_next_release()
        days_until = next_release.get('days_until', 999)
        indicator = next_release.get('indicator', 'CPI')
        
        if days_until > 3:
            return {
                'phase': 'NORMAL',
                'suggestion': 'Trade normally',
                'actions': []
            }
        elif days_until > 1:
            return {
                'phase': 'PRE_DATA',
                'suggestion': f'{indicator} release approaching - reduce exposure',
                'actions': [
                    'Reduce position sizes by 50%',
                    'Tighten stop losses',
                    'Prepare for volatility'
                ]
            }
        else:
            return {
                'phase': 'RELEASE_DAY',
                'suggestion': 'High volatility expected',
                'actions': [
                    'Avoid new positions until after release',
                    'Have orders ready at key levels',
                    'Wait 15-30 min after release for dust to settle'
                ]
            }
    
    def calculate_real_yield(self, nominal_yield: float = 4.5) -> Dict:
        """
        Calculate real yield (nominal - inflation) for macro context.
        """
        cpi = self.current_data.get('cpi_yoy', 3.0)
        real_yield = nominal_yield - cpi
        
        return {
            'nominal_yield': nominal_yield,
            'inflation': cpi,
            'real_yield': round(real_yield, 2),
            'real_yield_positive': real_yield > 0,
            'btc_implication': 'BEARISH' if real_yield > 2 else 'BULLISH'
        }
    
    def should_trade_now(self) -> Dict:
        """
        Simple decision: should we trade based on inflation calendar?
        """
        next_release = self.get_next_release()
        days_until = next_release.get('days_until', 999)
        
        if days_until <= 0:
            return {
                'should_trade': False,
                'reason': 'Inflation release today - wait for data',
                'resume_after': next_release.get('date')
            }
        elif days_until == 1:
            return {
                'should_trade': True,
                'caution': True,
                'reason': 'Inflation release tomorrow - reduce size'
            }
        else:
            return {
                'should_trade': True,
                'reason': 'No near-term inflation risk'
            }
    
    def get_summary(self) -> Dict:
        """
        Full inflation summary for dashboard.
        """
        return {
            'current_data': self.current_data,
            'trend': self.get_trend(),
            'next_release': self.get_next_release(),
            'strategy': self.get_pre_release_strategy(),
            'real_yield': self.calculate_real_yield(),
            'last_updated': datetime.now().isoformat()
        }
