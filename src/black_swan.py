"""
Black Swan Detector
Extreme outlier detection for market crashes and 6-sigma events.
"""
import numpy as np
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from collections import deque


class BlackSwanDetector:
    """
    Detects extreme market events (black swans) using statistical analysis.
    Features:
    - Z-score monitoring for 5-6 sigma events
    - Flash crash detection
    - Volatility regime shifts
    - Circuit breaker logic
    - Historical event tracking
    """
    
    def __init__(self):
        # Detection thresholds
        self.z_score_warning = 3.0    # 3 sigma = warning
        self.z_score_critical = 4.0   # 4 sigma = critical
        self.z_score_swan = 5.0       # 5 sigma = black swan
        
        # Flash crash detection
        self.flash_crash_pct = 0.10   # 10% move in short time
        self.flash_crash_window = 5   # 5 candles
        
        # Volatility monitoring
        self.vol_lookback = 20        # 20 periods for vol calculation
        self.vol_spike_threshold = 3  # 3x normal vol = spike
        
        # Price history for analysis
        self.price_history: Dict[str, deque] = {}
        self.max_history = 1000
        
        # Event log
        self.events: List[Dict] = []
        
        # Circuit breaker state
        self.circuit_breaker_active = False
        self.circuit_breaker_until: Optional[datetime] = None
    
    def check(self, close_prices: list, symbol: str = 'UNKNOWN') -> Dict:
        """
        Comprehensive black swan check.
        """
        if len(close_prices) < 200:
            return {'safe': True, 'reason': 'Insufficient data'}
        
        # Calculate returns
        prices = np.array(close_prices)
        returns = np.diff(np.log(prices))
        
        # Z-score analysis
        mean = np.mean(returns)
        std = np.std(returns)
        
        if std == 0:
            return {'safe': True, 'reason': 'No volatility'}
        
        last_return = returns[-1]
        z_score = (last_return - mean) / std
        
        # Classify event
        result = self._classify_event(z_score, last_return, prices)
        
        # Flash crash check
        flash_crash = self._check_flash_crash(prices)
        if flash_crash['detected']:
            result['flash_crash'] = flash_crash
            result['action'] = 'EMERGENCY_CLOSE'
        
        # Volatility regime check
        vol_regime = self._check_volatility_regime(returns)
        result['volatility'] = vol_regime
        
        # Log if significant
        if abs(z_score) >= self.z_score_warning:
            self._log_event(symbol, result)
        
        return result
    
    def _classify_event(self, z_score: float, last_return: float, 
                        prices: np.ndarray) -> Dict:
        """
        Classify the event based on z-score.
        """
        abs_z = abs(z_score)
        
        if abs_z >= self.z_score_swan:
            severity = 'BLACK_SWAN'
            action = 'EMERGENCY_CLOSE'
            safe = False
        elif abs_z >= self.z_score_critical:
            severity = 'CRITICAL'
            action = 'REDUCE_EXPOSURE'
            safe = False
        elif abs_z >= self.z_score_warning:
            severity = 'WARNING'
            action = 'MONITOR_CLOSELY'
            safe = True
        else:
            severity = 'NORMAL'
            action = 'NORMAL'
            safe = True
        
        direction = 'CRASH' if z_score < 0 else 'SPIKE'
        
        return {
            'z_score': round(z_score, 2),
            'severity': severity,
            'direction': direction,
            'safe': safe,
            'action': action,
            'last_return_pct': round(last_return * 100, 2),
            'current_price': float(prices[-1]),
            'timestamp': datetime.now().isoformat()
        }
    
    def _check_flash_crash(self, prices: np.ndarray) -> Dict:
        """
        Detect sudden flash crashes.
        """
        if len(prices) < self.flash_crash_window + 1:
            return {'detected': False}
        
        # Check last N candles
        recent = prices[-self.flash_crash_window:]
        high = np.max(recent)
        low = np.min(recent)
        current = prices[-1]
        
        # Calculate drop from recent high
        drop_pct = (high - current) / high if high > 0 else 0
        
        # Calculate spike from recent low
        spike_pct = (current - low) / low if low > 0 else 0
        
        detected = drop_pct >= self.flash_crash_pct or spike_pct >= self.flash_crash_pct
        
        return {
            'detected': detected,
            'type': 'CRASH' if drop_pct > spike_pct else 'SPIKE',
            'magnitude_pct': round(max(drop_pct, spike_pct) * 100, 2),
            'window_candles': self.flash_crash_window
        }
    
    def _check_volatility_regime(self, returns: np.ndarray) -> Dict:
        """
        Analyze volatility regime.
        """
        if len(returns) < self.vol_lookback * 2:
            return {'regime': 'UNKNOWN'}
        
        # Current volatility (recent)
        recent_vol = np.std(returns[-self.vol_lookback:])
        
        # Historical volatility
        historical_vol = np.std(returns[:-self.vol_lookback])
        
        if historical_vol == 0:
            return {'regime': 'UNKNOWN'}
        
        vol_ratio = recent_vol / historical_vol
        
        if vol_ratio >= self.vol_spike_threshold:
            regime = 'EXTREME'
        elif vol_ratio >= 2:
            regime = 'HIGH'
        elif vol_ratio >= 1.5:
            regime = 'ELEVATED'
        elif vol_ratio <= 0.5:
            regime = 'LOW'
        else:
            regime = 'NORMAL'
        
        return {
            'regime': regime,
            'current_vol': round(recent_vol * 100, 4),
            'historical_vol': round(historical_vol * 100, 4),
            'vol_ratio': round(vol_ratio, 2)
        }
    
    def _log_event(self, symbol: str, event_data: Dict):
        """
        Log a detected event.
        """
        event = {
            'symbol': symbol,
            **event_data
        }
        
        self.events.append(event)
        
        # Keep last 100 events
        if len(self.events) > 100:
            self.events = self.events[-100:]
        
        # Print alert
        print(f"[BLACK SWAN] {event_data['severity']}: {symbol} z={event_data['z_score']}")
    
    def activate_circuit_breaker(self, duration_minutes: int = 30):
        """
        Activate circuit breaker to halt all trading.
        """
        self.circuit_breaker_active = True
        self.circuit_breaker_until = datetime.now() + timedelta(minutes=duration_minutes)
        
        print(f"[CIRCUIT BREAKER] ACTIVATED for {duration_minutes} minutes")
        
        return {
            'status': 'ACTIVATED',
            'until': self.circuit_breaker_until.isoformat(),
            'duration_minutes': duration_minutes
        }
    
    def check_circuit_breaker(self) -> Dict:
        """
        Check if circuit breaker is active.
        """
        if not self.circuit_breaker_active:
            return {'active': False}
        
        if datetime.now() > self.circuit_breaker_until:
            self.circuit_breaker_active = False
            print("[CIRCUIT BREAKER] Deactivated - trading resumed")
            return {'active': False, 'just_deactivated': True}
        
        remaining = (self.circuit_breaker_until - datetime.now()).seconds // 60
        
        return {
            'active': True,
            'remaining_minutes': remaining,
            'until': self.circuit_breaker_until.isoformat()
        }
    
    def get_recent_events(self, hours: int = 24) -> List[Dict]:
        """
        Get recent significant events.
        """
        cutoff = datetime.now() - timedelta(hours=hours)
        
        return [
            e for e in self.events 
            if datetime.fromisoformat(e['timestamp']) > cutoff
        ]
    
    def calculate_risk_level(self, close_prices: list) -> Dict:
        """
        Calculate overall market risk level.
        """
        check_result = self.check(close_prices)
        
        # Combine factors
        risk_score = 0
        
        # Z-score contribution
        abs_z = abs(check_result.get('z_score', 0))
        risk_score += min(abs_z * 15, 50)
        
        # Volatility contribution
        vol = check_result.get('volatility', {})
        vol_regime = vol.get('regime', 'NORMAL')
        vol_scores = {'EXTREME': 30, 'HIGH': 20, 'ELEVATED': 10, 'NORMAL': 0, 'LOW': -10}
        risk_score += vol_scores.get(vol_regime, 0)
        
        # Flash crash contribution
        if check_result.get('flash_crash', {}).get('detected'):
            risk_score += 40
        
        # Classify overall risk
        if risk_score >= 70:
            risk_level = 'EXTREME'
            recommendation = 'EXIT_ALL_POSITIONS'
        elif risk_score >= 50:
            risk_level = 'HIGH'
            recommendation = 'REDUCE_EXPOSURE'
        elif risk_score >= 30:
            risk_level = 'ELEVATED'
            recommendation = 'TIGHTEN_STOPS'
        else:
            risk_level = 'NORMAL'
            recommendation = 'NORMAL_TRADING'
        
        return {
            'risk_score': risk_score,
            'risk_level': risk_level,
            'recommendation': recommendation,
            'components': {
                'z_score': check_result.get('z_score', 0),
                'volatility_regime': vol_regime,
                'flash_crash': check_result.get('flash_crash', {}).get('detected', False)
            }
        }
