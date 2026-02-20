"""
Fed Watcher
Monitor Federal Reserve events and trade based on interest rate decisions.
"""
import requests
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass


@dataclass
class FOMCMeeting:
    date: datetime
    decision: Optional[str]  # 'HIKE', 'CUT', 'HOLD'
    rate_change_bps: int     # Basis points
    current_rate: float
    projection: Optional[str]
    

class FedWatcher:
    """
    Monitors Federal Reserve policy and generates trading signals.
    Features:
    - FOMC meeting calendar
    - Rate decision impact analysis
    - Fed speaker sentiment tracking
    - Pre/Post meeting trading strategies
    """
    
    def __init__(self):
        # Historical rate data
        self.current_rate = 5.50  # As of 2024
        self.rate_history: List[Dict] = []
        
        # FOMC meeting schedule (2024 dates - update annually)
        self.fomc_schedule = [
            datetime(2024, 1, 31),
            datetime(2024, 3, 20),
            datetime(2024, 5, 1),
            datetime(2024, 6, 12),
            datetime(2024, 7, 31),
            datetime(2024, 9, 18),
            datetime(2024, 11, 7),
            datetime(2024, 12, 18),
        ]
        
        # Fed speakers to monitor
        self.fed_speakers = [
            'Powell', 'Waller', 'Williams', 'Barkin', 'Bostic',
            'Daly', 'Kashkari', 'Mester', 'Harker', 'Goolsbee'
        ]
        
        # Sentiment keywords
        self.hawkish_keywords = [
            'inflation', 'restrictive', 'hike', 'tighten', 'concerned',
            'persistent', 'vigilant', 'strong labor', 'data dependent'
        ]
        
        self.dovish_keywords = [
            'cut', 'ease', 'accommodative', 'slowdown', 'recession',
            'disinflation', 'cooling', 'soft landing', 'progress'
        ]
        
        # Market expectations (would come from futures in production)
        self.market_expectations = {
            'next_hike_prob': 0.05,
            'next_cut_prob': 0.70,
            'hold_prob': 0.25
        }
    
    def get_next_meeting(self) -> Dict:
        """
        Get the next FOMC meeting date and days until.
        """
        now = datetime.now()
        
        for meeting_date in self.fomc_schedule:
            if meeting_date > now:
                days_until = (meeting_date - now).days
                
                return {
                    'date': meeting_date.strftime('%Y-%m-%d'),
                    'days_until': days_until,
                    'is_imminent': days_until <= 7,
                    'expected_action': self._get_expected_action()
                }
        
        # If all dates passed, need to update schedule
        return {
            'date': 'Schedule needs update',
            'days_until': -1,
            'error': 'FOMC schedule outdated'
        }
    
    def _get_expected_action(self) -> str:
        """
        Get expected Fed action based on market probabilities.
        """
        exp = self.market_expectations
        
        if exp['next_cut_prob'] > 0.5:
            return 'CUT_EXPECTED'
        elif exp['next_hike_prob'] > 0.3:
            return 'HIKE_POSSIBLE'
        else:
            return 'HOLD_LIKELY'
    
    def analyze_fed_impact(self, decision: str, rate_change_bps: int = 0) -> Dict:
        """
        Analyze expected market impact of a Fed decision.
        """
        impacts = {
            'HIKE': {
                'btc_impact': 'BEARISH',
                'magnitude': 'STRONG' if rate_change_bps >= 50 else 'MODERATE',
                'reason': 'Higher rates reduce risk appetite and strengthen dollar',
                'trade_suggestion': 'REDUCE_EXPOSURE'
            },
            'CUT': {
                'btc_impact': 'BULLISH',
                'magnitude': 'STRONG' if rate_change_bps >= 50 else 'MODERATE',
                'reason': 'Lower rates increase risk appetite and weaken dollar',
                'trade_suggestion': 'INCREASE_EXPOSURE'
            },
            'HOLD': {
                'btc_impact': 'NEUTRAL',
                'magnitude': 'WEAK',
                'reason': 'No change in policy - focus shifts to Fed guidance',
                'trade_suggestion': 'MAINTAIN_POSITION'
            }
        }
        
        impact = impacts.get(decision, impacts['HOLD'])
        
        # Adjust for surprise factor
        expected = self._get_expected_action()
        if decision == 'CUT' and 'CUT' not in expected:
            impact['is_surprise'] = True
            impact['magnitude'] = 'VERY_STRONG'
        elif decision == 'HIKE' and 'HIKE' not in expected:
            impact['is_surprise'] = True
            impact['magnitude'] = 'VERY_STRONG'
        
        return impact
    
    def analyze_speaker_sentiment(self, text: str) -> Dict:
        """
        Analyze Fed speaker remarks for hawkish/dovish sentiment.
        """
        text_lower = text.lower()
        
        hawkish_score = sum(1 for kw in self.hawkish_keywords if kw in text_lower)
        dovish_score = sum(1 for kw in self.dovish_keywords if kw in text_lower)
        
        total = hawkish_score + dovish_score
        
        if total == 0:
            return {'sentiment': 'NEUTRAL', 'confidence': 0}
        
        if hawkish_score > dovish_score:
            sentiment = 'HAWKISH'
            score = hawkish_score / total
        elif dovish_score > hawkish_score:
            sentiment = 'DOVISH'
            score = dovish_score / total
        else:
            sentiment = 'MIXED'
            score = 0.5
        
        return {
            'sentiment': sentiment,
            'hawkish_count': hawkish_score,
            'dovish_count': dovish_score,
            'confidence': round(score, 2),
            'btc_implication': 'BULLISH' if sentiment == 'DOVISH' else 'BEARISH'
        }
    
    def get_pre_meeting_strategy(self) -> Dict:
        """
        Get trading strategy for days before FOMC meeting.
        """
        next_meeting = self.get_next_meeting()
        days_until = next_meeting.get('days_until', 999)
        
        if days_until > 7:
            return {
                'phase': 'NORMAL',
                'suggestion': 'Trade normally, no FOMC impact',
                'volatility_expected': 'NORMAL'
            }
        elif days_until > 2:
            return {
                'phase': 'PRE_FOMC',
                'suggestion': 'Reduce position sizes, expect lower volume pre-meeting',
                'volatility_expected': 'LOW_THEN_HIGH',
                'actions': [
                    'Tighten stop losses',
                    'Take partial profits',
                    'Avoid opening new large positions'
                ]
            }
        elif days_until >= 0:
            return {
                'phase': 'FOMC_DAY',
                'suggestion': 'High volatility expected - consider sitting out',
                'volatility_expected': 'EXTREME',
                'actions': [
                    'Close short-term positions before announcement',
                    'Prepare to trade the reaction',
                    'Have limit orders ready at key levels'
                ]
            }
        
        return {'phase': 'UNKNOWN'}
    
    def get_rate_history_signal(self) -> Dict:
        """
        Analyze rate hiking/cutting cycle for macro signal.
        """
        if self.current_rate >= 5.0:
            cycle = 'PEAK'
            bias = 'NEXT_MOVE_LIKELY_CUT'
            btc_outlook = 'BULLISH_LONG_TERM'
        elif self.current_rate >= 4.0:
            cycle = 'LATE_HIKE'
            bias = 'CUTS_COMING'
            btc_outlook = 'CAUTIOUSLY_BULLISH'
        elif self.current_rate >= 2.0:
            cycle = 'MID_CYCLE'
            bias = 'UNCERTAIN'
            btc_outlook = 'NEUTRAL'
        else:
            cycle = 'ACCOMMODATIVE'
            bias = 'EASY_MONEY'
            btc_outlook = 'BULLISH'
        
        return {
            'current_rate': self.current_rate,
            'cycle_phase': cycle,
            'policy_bias': bias,
            'btc_outlook': btc_outlook
        }
    
    def should_trade_now(self) -> Dict:
        """
        Simple decision: should we trade based on Fed calendar?
        """
        next_meeting = self.get_next_meeting()
        days_until = next_meeting.get('days_until', 999)
        
        if days_until <= 1:
            return {
                'should_trade': False,
                'reason': 'FOMC meeting imminent - high volatility risk',
                'resume_after': next_meeting.get('date')
            }
        elif days_until <= 3:
            return {
                'should_trade': True,
                'caution': True,
                'reason': 'FOMC approaching - reduce position sizes'
            }
        else:
            return {
                'should_trade': True,
                'reason': 'No near-term Fed risk',
                'next_event': next_meeting
            }
    
    def get_summary(self) -> Dict:
        """
        Get full Fed summary for dashboard.
        """
        return {
            'current_rate': self.current_rate,
            'next_meeting': self.get_next_meeting(),
            'market_expectations': self.market_expectations,
            'cycle_analysis': self.get_rate_history_signal(),
            'trading_strategy': self.get_pre_meeting_strategy(),
            'last_updated': datetime.now().isoformat()
        }
