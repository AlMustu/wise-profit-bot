"""
Example: SuperTrend Strategy
A popular trend-following strategy from YouTube/TradingView.

HOW TO USE:
1. Copy this file as a template for your own strategy.
2. Modify the `analyze()` method with your logic.
3. Restart the bot - it will auto-detect this file.
"""
import pandas as pd
import numpy as np
import sys
import os

# Add parent to path for proper imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.strategies.base_strategy import BaseStrategy


class SuperTrendStrategy(BaseStrategy):
    """
    SuperTrend Indicator Strategy.
    
    BUY: Price crosses above SuperTrend line.
    SELL: Price crosses below SuperTrend line.
    """
    
    name = "SuperTrend"
    version = "1.0.0"
    author = "Community"
    weight = 1.5  # Slightly higher weight for trend strategies
    
    def __init__(self, period: int = 10, multiplier: float = 3.0):
        self.period = period
        self.multiplier = multiplier
    
    def get_required_indicators(self) -> list:
        return ['ATR']  # We need ATR for SuperTrend calculation
    
    def _calculate_supertrend(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculate SuperTrend bands."""
        df = df.copy()
        
        # High-Low Average
        hl2 = (df['high'] + df['low']) / 2
        
        # ATR (should already be in df, but calculate if missing)
        if 'ATR' not in df.columns:
            tr = pd.DataFrame({
                'hl': df['high'] - df['low'],
                'hc': abs(df['high'] - df['close'].shift(1)),
                'lc': abs(df['low'] - df['close'].shift(1))
            }).max(axis=1)
            atr = tr.rolling(self.period).mean()
        else:
            atr = df['ATR']
        
        # Basic Bands
        df['upper_band'] = hl2 + (self.multiplier * atr)
        df['lower_band'] = hl2 - (self.multiplier * atr)
        
        # SuperTrend Calculation (Simplified)
        supertrend = [0] * len(df)
        direction = [1] * len(df)  # 1 = uptrend, -1 = downtrend
        
        for i in range(1, len(df)):
            if df['close'].iloc[i] > df['upper_band'].iloc[i-1]:
                direction[i] = 1
            elif df['close'].iloc[i] < df['lower_band'].iloc[i-1]:
                direction[i] = -1
            else:
                direction[i] = direction[i-1]
            
            if direction[i] == 1:
                supertrend[i] = df['lower_band'].iloc[i]
            else:
                supertrend[i] = df['upper_band'].iloc[i]
        
        df['supertrend'] = supertrend
        df['st_direction'] = direction
        
        return df
    
    def analyze(self, df: pd.DataFrame) -> dict:
        """
        Generate trading signal based on SuperTrend.
        """
        if len(df) < self.period + 5:
            return {'signal': 'NEUTRAL', 'score': 0, 'reason': 'Insufficient data'}
        
        df = self._calculate_supertrend(df)
        
        current = df.iloc[-1]
        previous = df.iloc[-2]
        
        signal = 'NEUTRAL'
        score = 0
        reason = "SuperTrend: No clear signal"
        
        # Crossover Logic
        if current['st_direction'] == 1 and previous['st_direction'] == -1:
            # Just flipped to uptrend
            signal = 'BUY'
            score = 3.0
            reason = f"SuperTrend: Bullish Crossover (Price > {current['supertrend']:.2f})"
        
        elif current['st_direction'] == -1 and previous['st_direction'] == 1:
            # Just flipped to downtrend
            signal = 'SELL'
            score = 3.0
            reason = f"SuperTrend: Bearish Crossover (Price < {current['supertrend']:.2f})"
        
        # Continuation signals (weaker)
        elif current['st_direction'] == 1:
            signal = 'NEUTRAL'  # Already in uptrend, wait for pullback
            score = 1.0
            reason = "SuperTrend: Uptrend continuation"
        
        elif current['st_direction'] == -1:
            signal = 'NEUTRAL'
            score = 1.0
            reason = "SuperTrend: Downtrend continuation"
        
        return {
            'signal': signal,
            'score': score,
            'reason': reason
        }
