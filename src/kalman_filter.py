"""
Kalman Filter
Recursive filter to estimate true price trend from noisy data.
"""
import numpy as np

class KalmanTrend:
    """
    Simple 1D Kalman Filter for price smoothing.
    """
    def __init__(self, process_noise=1e-5, measurement_noise=1e-1):
        self.process_noise = process_noise
        self.measurement_noise = measurement_noise
        self.postori_estimate = 0.0
        self.postori_error_estimate = 1.0

    def update(self, measurement: float):
        """
        Update the filter with a new price measurement.
        """
        # Prediction update
        priori_estimate = self.postori_estimate
        priori_error_estimate = self.postori_error_estimate + self.process_noise

        # Measurement update
        blending_factor = priori_error_estimate / (priori_error_estimate + self.measurement_noise)
        self.postori_estimate = priori_estimate + blending_factor * (measurement - priori_estimate)
        self.postori_error_estimate = (1 - blending_factor) * priori_error_estimate

        return self.postori_estimate

    def analyze(self, close_prices: list) -> dict:
        """
        Run filter over history to determine current trend.
        """
        if not close_prices:
            return {}
            
        # Reset relative to start of window for batch analysis
        self.postori_estimate = close_prices[0]
        self.postori_error_estimate = 1.0
        
        smoothed = []
        for p in close_prices:
            smoothed.append(self.update(p))
            
        current_price = close_prices[-1]
        kalman_price = smoothed[-1]
        
        # Trend classification
        trend = 'BULLISH' if current_price > kalman_price else 'BEARISH'
        deviation = (current_price - kalman_price) / kalman_price
        
        return {
            'kalman_price': round(kalman_price, 4),
            'current_price': current_price,
            'trend': trend,
            'deviation_pct': round(deviation * 100, 2),
            'signal_quality': 'HIGH' # Kalman adds lag but removes noise
        }
