"""
Base Strategy Interface
All custom user strategies must inherit from this class.
"""
from abc import ABC, abstractmethod
import pandas as pd


class BaseStrategy(ABC):
    """
    Abstract base class for user-defined trading strategies.
    
    To create your own strategy:
    1. Create a new .py file in the `user_strategies/` folder.
    2. Inherit from `BaseStrategy`.
    3. Implement the `analyze(df)` method.
    4. The bot will automatically pick it up on the next restart.
    """
    
    # Metadata for the strategy (Override in subclass)
    name: str = "Unnamed Strategy"
    version: str = "1.0.0"
    author: str = "Unknown"
    
    # Default weight for this strategy's signals
    weight: float = 1.0
    
    @abstractmethod
    def analyze(self, df: pd.DataFrame) -> dict:
        """
        Analyze the given DataFrame and return trading signals.
        
        Args:
            df: A pandas DataFrame with OHLCV data and pre-calculated indicators.
                Expected columns: 'open', 'high', 'low', 'close', 'volume',
                                  'EMA_20', 'EMA_50', 'RSI', 'MACD', etc.
        
        Returns:
            dict: {
                'signal': 'BUY' | 'SELL' | 'NEUTRAL',
                'score': float (0-5, higher = stronger signal),
                'reason': str (Human-readable explanation)
            }
        """
        pass
    
    def get_required_indicators(self) -> list:
        """
        Optional: Return a list of indicator names this strategy needs.
        The engine will ensure they are calculated before calling analyze().
        
        Example: ['EMA_20', 'EMA_50', 'RSI', 'MACD']
        """
        return []
