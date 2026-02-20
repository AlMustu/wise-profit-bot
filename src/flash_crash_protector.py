"""
Flash Crash Protection
Detects and protects against abnormal price drops.
"""
import numpy as np
from datetime import datetime, timedelta
from src.exchange_manager import ExchangeManager


class FlashCrashProtector:
    """
    Protects against flash crashes and extreme volatility.
    Features:
    - Detect abnormal price drops
    - Auto-pause trading during crashes
    - Resume when volatility normalizes
    """
    
    def __init__(self, exchange: ExchangeManager):
        self.exchange = exchange
        
        # Detection thresholds
        self.flash_crash_pct = 0.05      # 5% drop in short time = flash crash
        self.flash_spike_pct = 0.05      # 5% spike up = potential manipulation
        self.detection_minutes = 5        # Time window for detection
        
        # Volatility thresholds
        self.extreme_volatility_mult = 3  # 3x normal volatility = extreme
        
        # State
        self.is_paused = False
        self.pause_reason = None
        self.pause_start = None
        self.min_pause_minutes = 15       # Minimum pause duration
        
        # Price history for detection
        self.price_cache = {}
        self.volatility_baseline = {}
    
    def update_price(self, symbol: str, price: float):
        """
        Update price cache for crash detection.
        """
        if symbol not in self.price_cache:
            self.price_cache[symbol] = []
        
        self.price_cache[symbol].append({
            'price': price,
            'time': datetime.now()
        })
        
        # Keep only recent prices
        cutoff = datetime.now() - timedelta(minutes=30)
        self.price_cache[symbol] = [
            p for p in self.price_cache[symbol] if p['time'] > cutoff
        ]
    
    def detect_flash_crash(self, symbol: str) -> dict:
        """
        Detect if a flash crash is occurring.
        """
        if symbol not in self.price_cache or len(self.price_cache[symbol]) < 2:
            return {'crash_detected': False}
        
        prices = self.price_cache[symbol]
        current = prices[-1]['price']
        
        # Check price change over detection window
        cutoff = datetime.now() - timedelta(minutes=self.detection_minutes)
        recent_prices = [p for p in prices if p['time'] > cutoff]
        
        if not recent_prices:
            return {'crash_detected': False}
        
        window_high = max(p['price'] for p in recent_prices)
        window_low = min(p['price'] for p in recent_prices)
        
        # Calculate drops and spikes
        drop_from_high = (window_high - current) / window_high if window_high > 0 else 0
        spike_from_low = (current - window_low) / window_low if window_low > 0 else 0
        
        crash_detected = drop_from_high >= self.flash_crash_pct
        spike_detected = spike_from_low >= self.flash_spike_pct
        
        if crash_detected:
            return {
                'crash_detected': True,
                'type': 'FLASH_CRASH',
                'drop_pct': round(drop_from_high * 100, 2),
                'window_high': window_high,
                'current': current,
                'recommendation': 'PAUSE_TRADING'
            }
        
        if spike_detected:
            return {
                'crash_detected': True,
                'type': 'FLASH_SPIKE',
                'spike_pct': round(spike_from_low * 100, 2),
                'window_low': window_low,
                'current': current,
                'recommendation': 'CAUTION'
            }
        
        return {'crash_detected': False}
    
    def check_volatility(self, symbol: str) -> dict:
        """
        Check if volatility is extreme compared to baseline.
        """
        try:
            # Get recent candles
            df = self.exchange.fetch_ohlcv(symbol, '1m', 60)
            
            if df.empty or len(df) < 30:
                return {'extreme': False}
            
            # Calculate current volatility (last 10 candles)
            recent = df.tail(10)
            current_vol = recent['close'].pct_change().std()
            
            # Calculate baseline volatility (previous 30 candles)
            baseline = df.iloc[-40:-10]
            baseline_vol = baseline['close'].pct_change().std()
            
            # Store baseline
            self.volatility_baseline[symbol] = baseline_vol
            
            # Check if extreme
            vol_ratio = current_vol / baseline_vol if baseline_vol > 0 else 1
            extreme = vol_ratio >= self.extreme_volatility_mult
            
            return {
                'extreme': extreme,
                'current_vol': round(current_vol * 100, 3),
                'baseline_vol': round(baseline_vol * 100, 3),
                'vol_ratio': round(vol_ratio, 2),
                'recommendation': 'REDUCE_SIZE' if extreme else 'NORMAL'
            }
            
        except Exception as e:
            return {'extreme': False, 'error': str(e)}
    
    def should_pause(self, symbol: str) -> dict:
        """
        Check if trading should be paused.
        """
        # Already paused
        if self.is_paused:
            elapsed = (datetime.now() - self.pause_start).total_seconds() / 60
            if elapsed < self.min_pause_minutes:
                return {
                    'pause': True,
                    'reason': self.pause_reason,
                    'minutes_remaining': round(self.min_pause_minutes - elapsed, 1)
                }
            else:
                # Check if safe to resume
                volatility = self.check_volatility(symbol)
                if not volatility['extreme']:
                    self.is_paused = False
                    self.pause_reason = None
                    return {'pause': False, 'status': 'RESUMED'}
        
        # Check for crash
        crash = self.detect_flash_crash(symbol)
        if crash['crash_detected']:
            self.is_paused = True
            self.pause_reason = crash['type']
            self.pause_start = datetime.now()
            return {
                'pause': True,
                'reason': crash['type'],
                'details': crash
            }
        
        # Check volatility
        volatility = self.check_volatility(symbol)
        if volatility.get('extreme'):
            return {
                'pause': False,
                'warning': 'Extreme volatility',
                'recommendation': 'REDUCE_POSITION_SIZE'
            }
        
        return {'pause': False}
    
    def force_resume(self):
        """
        Force resume trading (manual override).
        """
        self.is_paused = False
        self.pause_reason = None
    
    def get_status(self) -> dict:
        """
        Get current protection status.
        """
        return {
            'is_paused': self.is_paused,
            'pause_reason': self.pause_reason,
            'pause_start': self.pause_start.isoformat() if self.pause_start else None,
            'monitored_symbols': list(self.price_cache.keys())
        }
    
    def analyze_market_health(self, symbols: list) -> dict:
        """
        Analyze overall market health.
        """
        crashes = 0
        extreme_vol = 0
        
        for symbol in symbols:
            crash = self.detect_flash_crash(symbol)
            if crash['crash_detected']:
                crashes += 1
            
            vol = self.check_volatility(symbol)
            if vol.get('extreme'):
                extreme_vol += 1
        
        total = len(symbols)
        
        if crashes > total * 0.3:
            health = 'CRITICAL'
        elif extreme_vol > total * 0.5:
            health = 'POOR'
        elif crashes > 0 or extreme_vol > 0:
            health = 'CAUTION'
        else:
            health = 'HEALTHY'
        
        return {
            'health': health,
            'crashes_detected': crashes,
            'extreme_volatility': extreme_vol,
            'symbols_checked': total,
            'recommendation': 'PAUSE_ALL' if health == 'CRITICAL' else 'NORMAL'
        }
