"""
Adaptive Timeframe Switcher
Automatically adjusts trading timeframe based on market volatility.
"""
import pandas as pd
from src.exchange_manager import ExchangeManager


class AdaptiveTimeframe:
    """
    Dynamically switches between timeframes based on market conditions.
    Use lower timeframes in high volatility, higher in low volatility.
    """
    
    def __init__(self, exchange: ExchangeManager):
        self.exchange = exchange
        
        # Timeframe hierarchy (fast to slow)
        self.timeframes = ['1m', '5m', '15m', '1h', '4h', '1d']
        
        # Volatility thresholds (ATR as % of price)
        self.high_volatility = 0.03   # 3%+ = high volatility
        self.low_volatility = 0.01    # 1% or less = low volatility
        
        # Default timeframes
        self.default_fast = '5m'
        self.default_slow = '1h'
    
    def calculate_volatility(self, symbol: str, timeframe: str = '1h', periods: int = 20) -> float:
        """
        Calculate volatility as ATR / Price percentage.
        """
        try:
            df = self.exchange.fetch_ohlcv(symbol, timeframe, periods + 10)
            
            if df.empty or len(df) < periods:
                return 0.02  # Default moderate
            
            # Calculate ATR manually
            df['tr'] = df.apply(
                lambda x: max(
                    x['high'] - x['low'],
                    abs(x['high'] - x['close']),
                    abs(x['low'] - x['close'])
                ), axis=1
            )
            
            atr = df['tr'].tail(periods).mean()
            current_price = df['close'].iloc[-1]
            
            return atr / current_price if current_price > 0 else 0.02
            
        except Exception as e:
            print(f"[ADAPTIVE TF] Error: {e}")
            return 0.02
    
    def get_optimal_timeframe(self, symbol: str) -> dict:
        """
        Determine optimal timeframe based on current volatility.
        """
        volatility = self.calculate_volatility(symbol)
        
        if volatility >= self.high_volatility:
            # High volatility - use faster timeframes for quick entries/exits
            fast_tf = '1m'
            trend_tf = '15m'
            mode = 'SCALPING'
            reason = f"High volatility ({volatility:.1%}) - faster entries"
        elif volatility <= self.low_volatility:
            # Low volatility - use slower timeframes, avoid choppy 1m charts
            fast_tf = '15m'
            trend_tf = '4h'
            mode = 'SWING'
            reason = f"Low volatility ({volatility:.1%}) - avoid noise"
        else:
            # Moderate volatility - standard settings
            fast_tf = '5m'
            trend_tf = '1h'
            mode = 'INTRADAY'
            reason = f"Normal volatility ({volatility:.1%}) - standard settings"
        
        return {
            'fast_timeframe': fast_tf,
            'trend_timeframe': trend_tf,
            'mode': mode,
            'volatility': round(volatility * 100, 2),
            'reason': reason
        }
    
    def get_multi_timeframe_data(self, symbol: str) -> dict:
        """
        Fetch data for multiple timeframes for MTF analysis.
        """
        optimal = self.get_optimal_timeframe(symbol)
        
        data = {}
        
        # Fast timeframe
        data['fast'] = {
            'timeframe': optimal['fast_timeframe'],
            'df': self.exchange.fetch_ohlcv(symbol, optimal['fast_timeframe'], 100)
        }
        
        # Trend timeframe
        data['trend'] = {
            'timeframe': optimal['trend_timeframe'],
            'df': self.exchange.fetch_ohlcv(symbol, optimal['trend_timeframe'], 100)
        }
        
        # Higher timeframe for macro trend
        data['macro'] = {
            'timeframe': '1d',
            'df': self.exchange.fetch_ohlcv(symbol, '1d', 50)
        }
        
        return {
            'symbol': symbol,
            'mode': optimal['mode'],
            'data': data,
            'optimal': optimal
        }
    
    def get_volatility_regime(self, symbol: str) -> dict:
        """
        Get volatility regime across timeframes.
        """
        regimes = {}
        
        for tf in ['1h', '4h', '1d']:
            vol = self.calculate_volatility(symbol, tf)
            
            if vol >= self.high_volatility:
                regime = 'HIGH'
            elif vol <= self.low_volatility:
                regime = 'LOW'
            else:
                regime = 'NORMAL'
            
            regimes[tf] = {
                'volatility': round(vol * 100, 2),
                'regime': regime
            }
        
        # Determine overall regime
        high_count = sum(1 for r in regimes.values() if r['regime'] == 'HIGH')
        low_count = sum(1 for r in regimes.values() if r['regime'] == 'LOW')
        
        if high_count >= 2:
            overall = 'HIGH'
        elif low_count >= 2:
            overall = 'LOW'
        else:
            overall = 'NORMAL'
        
        return {
            'overall': overall,
            'timeframes': regimes,
            'recommendation': self._get_recommendation(overall)
        }
    
    def _get_recommendation(self, regime: str) -> str:
        """
        Get trading recommendation based on volatility regime.
        """
        if regime == 'HIGH':
            return "Use tight stops, quick profits. Consider reducing position size."
        elif regime == 'LOW':
            return "Wider stops, bigger targets. Look for breakout setups."
        else:
            return "Standard risk management. Normal trading conditions."
    
    def should_switch_timeframe(self, current_tf: str, symbol: str) -> dict:
        """
        Check if timeframe should be switched.
        """
        optimal = self.get_optimal_timeframe(symbol)
        
        should_switch = optimal['fast_timeframe'] != current_tf
        
        return {
            'switch': should_switch,
            'current': current_tf,
            'recommended': optimal['fast_timeframe'],
            'reason': optimal['reason'] if should_switch else 'Current timeframe is optimal'
        }
    
    def get_entry_timing(self, symbol: str) -> dict:
        """
        Get optimal entry timing based on multi-timeframe analysis.
        """
        mtf = self.get_multi_timeframe_data(symbol)
        
        # Check trend alignment
        trends = {}
        
        for key, data in mtf['data'].items():
            df = data['df']
            if df.empty or len(df) < 20:
                continue
            
            # Simple trend: close vs EMA20
            ema20 = df['close'].rolling(20).mean().iloc[-1]
            current = df['close'].iloc[-1]
            
            trends[key] = 'BULLISH' if current > ema20 else 'BEARISH'
        
        # All timeframes aligned = strong signal
        values = list(trends.values())
        if values and all(v == values[0] for v in values):
            alignment = 'ALIGNED'
            direction = values[0]
            confidence = 'HIGH'
        else:
            alignment = 'MIXED'
            direction = 'NEUTRAL'
            confidence = 'LOW'
        
        return {
            'symbol': symbol,
            'trends': trends,
            'alignment': alignment,
            'direction': direction,
            'confidence': confidence,
            'mode': mtf['mode']
        }
