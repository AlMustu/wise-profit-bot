"""
Market Regime Detector
Determines if the market is Trending Up, Trending Down, or Ranging.
"""
import pandas as pd


class MarketRegime:
    """
    Detects market conditions for adaptive strategy selection.
    """
    
    TRENDING_UP = "TRENDING_UP"
    TRENDING_DOWN = "TRENDING_DOWN"
    RANGING = "RANGING"
    
    @staticmethod
    def detect(df: pd.DataFrame) -> dict:
        """
        Analyzes a DataFrame with OHLCV + indicators and returns market regime.
        
        Required columns: close, EMA_20, EMA_50, high, low
        Optional: ADX (if not present, will be estimated)
        
        Returns:
            dict: {
                'regime': 'TRENDING_UP' | 'TRENDING_DOWN' | 'RANGING',
                'strength': float (0-100),
                'description': str
            }
        """
        if df.empty or len(df) < 50:
            return {'regime': MarketRegime.RANGING, 'strength': 0, 'description': 'Insufficient data'}
        
        current = df.iloc[-1]
        lookback = df.tail(20)
        
        # 1. EMA Trend Direction
        ema_bullish = current['EMA_20'] > current['EMA_50']
        ema_bearish = current['EMA_20'] < current['EMA_50']
        
        # 2. ADX for trend strength (if available)
        adx_value = current.get('ADX', 0)
        if adx_value == 0:
            # Estimate trend strength from price movement
            price_range = lookback['high'].max() - lookback['low'].min()
            avg_price = lookback['close'].mean()
            volatility_pct = (price_range / avg_price) * 100
            adx_value = min(volatility_pct * 5, 100)  # Rough approximation
        
        # 3. Higher Highs / Lower Lows check
        highs = lookback['high'].values
        lows = lookback['low'].values
        
        higher_highs = sum(1 for i in range(1, len(highs)) if highs[i] > highs[i-1])
        lower_lows = sum(1 for i in range(1, len(lows)) if lows[i] < lows[i-1])
        
        hh_ratio = higher_highs / (len(highs) - 1) if len(highs) > 1 else 0.5
        ll_ratio = lower_lows / (len(lows) - 1) if len(lows) > 1 else 0.5
        
        # 4. Determine Regime
        if adx_value > 25:
            # Trending market
            if ema_bullish and hh_ratio > 0.5:
                return {
                    'regime': MarketRegime.TRENDING_UP,
                    'strength': adx_value,
                    'description': f'Uptrend (ADX: {adx_value:.1f}, HH: {hh_ratio:.0%})'
                }
            elif ema_bearish and ll_ratio > 0.5:
                return {
                    'regime': MarketRegime.TRENDING_DOWN,
                    'strength': adx_value,
                    'description': f'Downtrend (ADX: {adx_value:.1f}, LL: {ll_ratio:.0%})'
                }
        
        # Default to ranging
        return {
            'regime': MarketRegime.RANGING,
            'strength': 100 - adx_value,
            'description': f'Range-bound (ADX: {adx_value:.1f})'
        }
    
    @staticmethod
    def get_scalp_bias(regime: str) -> str:
        """
        Returns the recommended scalping bias based on market regime.
        
        Returns:
            'BUY_ONLY' | 'SELL_ONLY' | 'BOTH' | 'SKIP'
        """
        if regime == MarketRegime.TRENDING_UP:
            return 'BUY_ONLY'  # Only buy dips in uptrend
        elif regime == MarketRegime.TRENDING_DOWN:
            return 'SKIP'  # Don't scalp in downtrends (spot only)
        else:
            return 'BOTH'  # Mean reversion in ranges
