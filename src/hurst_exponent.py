"""
Hurst Exponent
Determine if market is trending, mean-reverting, or random.
"""
import numpy as np

class HurstExponent:
    """
    Calculates the Hurst Exponent to analyze time series long-term memory.
    H < 0.5: Mean Reverting
    H = 0.5: Geometric Brownian Motion (Random)
    H > 0.5: Trending (Persistent)
    """
    def __init__(self):
        pass
        
    def calculate(self, time_series, lags=None):
        """
        Calculate Hurst Exponent.
        """
        ts = np.array(time_series)
        if len(ts) < 100:
            return 0.5 # Default to random
            
        lags = lags or range(2, 20)
        tau = []
        for lag in lags:
            # Standard Deviation of differences
            diff = np.subtract(ts[lag:], ts[:-lag])
            tau.append(np.sqrt(np.std(diff)))
            
        # Linear fit to log-log plot
        try:
            m = np.polyfit(np.log(lags), np.log(tau), 1)
            hurst = m[0] * 2.0 # simplified R/S analysis approx often needs adjustment, 
                               # but standard deviation scaling method gives H directly from slope usually.
                               # Correct generalized exponent logic: var(tau) ~ tau^(2H) => std ~ tau^H
            # Re-evaluating: std(diff) ~ lag^H. slope of log(std) vs log(lag) IS H.
            hurst = m[0] 
        except:
            hurst = 0.5
            
        return hurst

    def analyze(self, close_prices: list) -> dict:
        h = self.calculate(close_prices)
        
        if h < 0.4:
            regime = 'MEAN_REVERTING'
        elif h > 0.6:
            regime = 'TRENDING'
        else:
            regime = 'RANDOM'
            
        return {
            'hurst_exponent': round(h, 3),
            'regime': regime,
            'confidence': abs(h - 0.5) * 2 # 0 to 1 scale roughly
        }
