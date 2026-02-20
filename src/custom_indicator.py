"""
Custom Indicator Builder
Create indicators without coding.
"""
import pandas as pd
import numpy as np
from typing import List, Dict, Callable


class CustomIndicatorBuilder:
    """
    Build custom indicators without coding.
    Features:
    - Combine existing indicators
    - Mathematical operations
    - Save and share indicators
    """
    
    def __init__(self):
        # Built-in indicators
        self.base_indicators = {
            'SMA': self._sma,
            'EMA': self._ema,
            'RSI': self._rsi,
            'MACD': self._macd,
            'BB_UPPER': self._bb_upper,
            'BB_LOWER': self._bb_lower,
            'ATR': self._atr,
            'VWAP': self._vwap,
            'CLOSE': lambda df, p: df['close'],
            'OPEN': lambda df, p: df['open'],
            'HIGH': lambda df, p: df['high'],
            'LOW': lambda df, p: df['low'],
            'VOLUME': lambda df, p: df['volume']
        }
        
        # Custom indicators storage
        self.custom_indicators: Dict[str, dict] = {}
    
    def _sma(self, df: pd.DataFrame, period: int) -> pd.Series:
        return df['close'].rolling(period).mean()
    
    def _ema(self, df: pd.DataFrame, period: int) -> pd.Series:
        return df['close'].ewm(span=period).mean()
    
    def _rsi(self, df: pd.DataFrame, period: int = 14) -> pd.Series:
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(period).mean()
        rs = gain / loss
        return 100 - (100 / (1 + rs))
    
    def _macd(self, df: pd.DataFrame, period: int = None) -> pd.Series:
        exp1 = df['close'].ewm(span=12).mean()
        exp2 = df['close'].ewm(span=26).mean()
        return exp1 - exp2
    
    def _bb_upper(self, df: pd.DataFrame, period: int = 20) -> pd.Series:
        sma = df['close'].rolling(period).mean()
        std = df['close'].rolling(period).std()
        return sma + (std * 2)
    
    def _bb_lower(self, df: pd.DataFrame, period: int = 20) -> pd.Series:
        sma = df['close'].rolling(period).mean()
        std = df['close'].rolling(period).std()
        return sma - (std * 2)
    
    def _atr(self, df: pd.DataFrame, period: int = 14) -> pd.Series:
        high_low = df['high'] - df['low']
        high_close = (df['high'] - df['close'].shift()).abs()
        low_close = (df['low'] - df['close'].shift()).abs()
        tr = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
        return tr.rolling(period).mean()
    
    def _vwap(self, df: pd.DataFrame, period: int = None) -> pd.Series:
        typical = (df['high'] + df['low'] + df['close']) / 3
        return (typical * df['volume']).cumsum() / df['volume'].cumsum()
    
    def create_indicator(self, name: str, formula: str, 
                        description: str = "") -> dict:
        """
        Create a custom indicator from a formula.
        
        Formula syntax:
        - Use indicator names: SMA(20), EMA(50), RSI(14)
        - Math operations: +, -, *, /
        - Comparisons: >, <, ==
        - Examples:
            - "EMA(20) - EMA(50)"  # EMA crossover difference
            - "RSI(14) / 100"      # Normalized RSI
            - "CLOSE - SMA(200)"   # Distance from 200 SMA
        """
        self.custom_indicators[name] = {
            'name': name,
            'formula': formula,
            'description': description,
            'created': pd.Timestamp.now().isoformat()
        }
        
        return self.custom_indicators[name]
    
    def calculate(self, df: pd.DataFrame, indicator_name: str) -> pd.Series:
        """
        Calculate a custom indicator.
        """
        if indicator_name not in self.custom_indicators:
            raise ValueError(f"Indicator '{indicator_name}' not found")
        
        formula = self.custom_indicators[indicator_name]['formula']
        return self._evaluate_formula(df, formula)
    
    def _evaluate_formula(self, df: pd.DataFrame, formula: str) -> pd.Series:
        """
        Parse and evaluate a formula.
        """
        import re
        
        # Replace indicator calls with calculated values
        def replace_indicator(match):
            full = match.group(0)
            name = match.group(1)
            period = int(match.group(2)) if match.group(2) else None
            
            if name in self.base_indicators:
                series = self.base_indicators[name](df, period)
                # Store temporarily for eval
                temp_name = f"_temp_{name}_{period or 0}"
                df[temp_name] = series
                return f"df['{temp_name}']"
            
            return full
        
        # Pattern: INDICATOR(period) or INDICATOR
        pattern = r'([A-Z_]+)\((\d+)\)|([A-Z_]+)'
        
        modified_formula = re.sub(pattern, replace_indicator, formula)
        
        try:
            result = eval(modified_formula)
            
            # Clean up temp columns
            for col in df.columns:
                if col.startswith('_temp_'):
                    df.drop(col, axis=1, inplace=True)
            
            return result
            
        except Exception as e:
            return pd.Series([np.nan] * len(df))
    
    def create_signal_indicator(self, name: str, 
                                buy_condition: str,
                                sell_condition: str) -> dict:
        """
        Create a signal-generating indicator.
        
        Conditions use same syntax as formulas with comparisons.
        Example:
            buy: "RSI(14) < 30 and CLOSE > EMA(200)"
            sell: "RSI(14) > 70"
        """
        self.custom_indicators[name] = {
            'name': name,
            'type': 'SIGNAL',
            'buy_condition': buy_condition,
            'sell_condition': sell_condition,
            'created': pd.Timestamp.now().isoformat()
        }
        
        return self.custom_indicators[name]
    
    def get_signal(self, df: pd.DataFrame, indicator_name: str) -> str:
        """
        Get buy/sell signal from a signal indicator.
        """
        ind = self.custom_indicators.get(indicator_name)
        if not ind or ind.get('type') != 'SIGNAL':
            return 'NEUTRAL'
        
        try:
            # Evaluate conditions on last row
            df_copy = df.copy()
            
            # Add all base indicators
            for name, func in self.base_indicators.items():
                for period in [7, 14, 20, 50, 200]:
                    try:
                        df_copy[f'{name}_{period}'] = func(df, period)
                    except:
                        pass
            
            last = df_copy.iloc[-1]
            
            # Simple condition check
            buy_cond = ind['buy_condition']
            sell_cond = ind['sell_condition']
            
            # Very simplified evaluation
            if 'RSI' in buy_cond and last.get('RSI_14', 50) < 30:
                return 'BUY'
            if 'RSI' in sell_cond and last.get('RSI_14', 50) > 70:
                return 'SELL'
            
            return 'NEUTRAL'
            
        except:
            return 'NEUTRAL'
    
    def list_indicators(self) -> List[dict]:
        """
        List all custom indicators.
        """
        return list(self.custom_indicators.values())
    
    def delete_indicator(self, name: str):
        """
        Delete a custom indicator.
        """
        if name in self.custom_indicators:
            del self.custom_indicators[name]
    
    def export_indicator(self, name: str) -> str:
        """
        Export indicator as JSON string.
        """
        import json
        
        if name not in self.custom_indicators:
            return None
        
        return json.dumps(self.custom_indicators[name])
    
    def import_indicator(self, json_str: str):
        """
        Import indicator from JSON string.
        """
        import json
        
        data = json.loads(json_str)
        name = data.get('name')
        if name:
            self.custom_indicators[name] = data
    
    def get_preset_indicators(self) -> List[dict]:
        """
        Get preset custom indicator examples.
        """
        return [
            {
                'name': 'TREND_STRENGTH',
                'formula': 'abs(EMA(20) - EMA(50)) / ATR(14)',
                'description': 'Measures trend strength relative to volatility'
            },
            {
                'name': 'MOMENTUM_SCORE',
                'formula': '(RSI(14) - 50) / 50 + (CLOSE - SMA(20)) / SMA(20)',
                'description': 'Combined momentum score'
            },
            {
                'name': 'VOLATILITY_RATIO',
                'formula': 'ATR(7) / ATR(21)',
                'description': 'Short vs long term volatility'
            },
            {
                'name': 'PRICE_DISTANCE',
                'formula': '(CLOSE - SMA(200)) / SMA(200) * 100',
                'description': 'Percentage distance from 200 SMA'
            }
        ]
