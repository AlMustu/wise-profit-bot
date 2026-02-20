"""
Wavelet Transform
Time-frequency analysis for detecting localized patterns.
"""
import numpy as np
try:
    import pywt
except ImportError:
    pywt = None

class WaveletAnalyzer:
    """
    Wavelet decomposition to separate noise from signal.
    """
    def __init__(self):
        self.available = pywt is not None

    def denoise(self, data, wavelet='db4', level=1):
        if not self.available:
            return data
            
        # Decompose
        coeff = pywt.wavedec(data, wavelet, mode="per")
        # Calc universal threshold
        sigma = (1/0.6745) * np.median(np.abs(coeff[-level] - np.median(coeff[-level])))
        uthresh = sigma * np.sqrt(2 * np.log(len(data)))
        # Threshold
        coeff[1:] = (pywt.threshold(i, value=uthresh, mode='soft') for i in coeff[1:])
        # Reconstruct
        return pywt.waverec(coeff, wavelet, mode="per")

    def analyze(self, close_prices: list) -> dict:
        if not self.available:
            return {'error': 'PyWavelets not installed'}
            
        data = np.array(close_prices)
        if len(data) < 16:
            return {'error': 'Not enough data'}
            
        denoised = self.denoise(data)
        
        # Compare last price of denoised vs raw
        raw_last = data[-1]
        clean_last = denoised[-1]
        
        # Slope of clean data
        clean_slope = denoised[-1] - denoised[-3] 
        
        return {
            'raw_price': raw_last,
            'wavelet_price': round(clean_last, 4),
            'noise_component': round(raw_last - clean_last, 4),
            'underlying_trend': 'UP' if clean_slope > 0 else 'DOWN',
            'slope': round(clean_slope, 5)
        }
