"""
Fourier Cycle Detector
Decompose price action into dominant time cycles.
"""
import numpy as np
from typing import Dict, List

class FourierCycleDetector:
    """
    Uses Fast Fourier Transform (FFT) to detect dominant market cycles.
    """
    def __init__(self):
        self.dominant_cycles: List[float] = []

    def analyze(self, close_prices: List[float]) -> Dict:
        """
        Perform spectral analysis on price data.
        """
        if len(close_prices) < 50:
            return {'error': 'Insufficient data'}

        # Detrend the data (remove linear trend)
        prices = np.array(close_prices)
        linear_trend = np.polyfit(np.arange(len(prices)), prices, 1)
        detrended = prices - (linear_trend[0] * np.arange(len(prices)) + linear_trend[1])

        # Apply FFT
        fft_coeffs = np.fft.rfft(detrended)
        frequencies = np.fft.rfftfreq(len(detrended))
        
        # Calculate power spectrum
        power = np.abs(fft_coeffs) ** 2
        
        # Find dominant frequencies (ignore DC component)
        power[0] = 0
        peak_idx = np.argmax(power)
        
        dominant_freq = frequencies[peak_idx]
        cycle_length = 1 / dominant_freq if dominant_freq > 0 else 0
        
        # Identify top 3 cycles
        sorted_indices = np.argsort(power)[::-1]
        top_cycles = []
        for idx in sorted_indices[:3]:
            freq = frequencies[idx]
            if freq > 0:
                top_cycles.append(round(1 / freq, 2))

        self.dominant_cycles = top_cycles

        # Prediction: Determine signal based on current cycle phase
        # If we're early in a long cycle, expect continuation
        cycle_strength = float(np.max(power) / np.sum(power)) if np.sum(power) > 0 else 0
        
        # Signal logic: Strong cycle detection with uptrend = BUY
        # Check if recent prices are in uptrend
        recent_trend = (close_prices[-1] - close_prices[-10]) / close_prices[-10] if len(close_prices) >= 10 else 0
        
        if cycle_strength > 0.2 and recent_trend > 0.01:
            signal = 'BUY'
        elif cycle_strength > 0.2 and recent_trend < -0.01:
            signal = 'SELL'
        else:
            signal = 'NEUTRAL'
        
        return {
            'dominant_cycle_length': round(cycle_length, 2),
            'top_3_cycles': top_cycles,
            'signal': signal,
            'strength': cycle_strength,
            'trend': round(recent_trend * 100, 2)
        }
