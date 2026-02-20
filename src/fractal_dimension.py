"""
Fractal Dimension
Measure market roughness and complexity.
"""
import numpy as np
import math

class FractalDimension:
    """
    Calculates Fractal Dimension (D) of price curve.
    Uses a simplified box-counting or variation method.
    D ~ 1.0 (Line/Smooth) -> D ~ 2.0 (Plane/Rough)
    """
    def __init__(self):
        pass

    def calculate_sevcik(self, data):
        """
        Calculate Sevcik Fractal Dimension.
        """
        n = len(data)
        if n < 2:
            return 1.0
            
        data_norm = (data - np.min(data)) / (np.max(data) - np.min(data))
        
        length = 0
        for i in range(1, n):
            # Euclidean distance between points in normalized space
            dx = 1 / (n - 1)
            dy = data_norm[i] - data_norm[i-1]
            length += math.sqrt(dx**2 + dy**2)
            
        return 1 + (math.log(length) + math.log(2)) / math.log(2 * (n - 1))

    def analyze(self, close_prices: list) -> dict:
        dim = self.calculate_sevcik(np.array(close_prices))
        
        # Interpretation
        # 1.0 - 1.2: Trending, efficient
        # 1.2 - 1.5: Random walk
        # > 1.5: Mean reverting, choppy
        
        if dim < 1.25:
            state = 'TRENDING'
        elif dim > 1.5:
            state = 'CHOPPY'
        else:
            state = 'RANDOM'
            
        return {
            'fractal_dimension': round(dim, 4),
            'market_roughness': state,
            'complexity_score': round((dim - 1) * 100, 1)
        }
