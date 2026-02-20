"""
Entropy Monitor
Measure market chaos and randomness using Shannon Entropy.
"""
import numpy as np
from collections import Counter
import math

class EntropyMonitor:
    """
    Monitors market entropy to detect phase transitions (Order -> Chaos).
    """
    def __init__(self):
        pass

    def calculate_shannon_entropy(self, data: list) -> float:
        """
        Calculate Shannon Entropy of a dataset.
        """
        if not data:
            return 0.0
        
        # Discretize returns into bins to form a probability distribution
        counts = Counter(data)
        probabilities = [count / len(data) for count in counts.values()]
        
        entropy = -sum(p * math.log2(p) for p in probabilities if p > 0)
        return entropy

    def analyze(self, close_prices: list) -> dict:
        """
        Analyze price entropy.
        """
        if len(close_prices) < 30:
            return {'entropy': 0, 'state': 'UNKNOWN'}
            
        prices = np.array(close_prices)
        returns = np.diff(np.log(prices))
        
        # Bin the returns
        hist, _ = np.histogram(returns, bins='auto')
        probabilities = hist / np.sum(hist)
        
        entropy = -np.sum(probabilities * np.log2(probabilities + 1e-10))
        
        # Normalizing entropy (0 to 1) roughly
        max_entropy = np.log2(len(hist)) if len(hist) > 0 else 1
        normalized_entropy = entropy / max_entropy if max_entropy > 0 else 0
        
        # Determine state
        if normalized_entropy < 0.4:
            state = 'ORDERED (Trending)'
        elif normalized_entropy > 0.8:
            state = 'CHAOTIC (Unpredictable)'
        else:
            state = 'RANDOM WALK'
            
        return {
            'entropy': round(entropy, 4),
            'normalized': round(normalized_entropy, 2),
            'state': state,
            'is_tradeable': normalized_entropy < 0.7
        }
