"""
Market Regime Classifier
ML-based market regime detection.
"""
import numpy as np
import pandas as pd
from datetime import datetime
from typing import Tuple


class RegimeClassifier:
    """
    ML-based market regime classification.
    Features:
    - Bull/Bear/Sideways detection
    - Regime probability scoring
    - Strategy adjustment per regime
    """
    
    def __init__(self, exchange=None):
        self.exchange = exchange
        
        # Regime definitions
        self.regimes = ['BULL', 'BEAR', 'SIDEWAYS', 'VOLATILE']
        
        # Current regime cache
        self.current_regime = {}
        
        # Regime history
        self.regime_history = []
        
        # Thresholds
        self.trend_threshold = 0.02    # 2% move = trend
        self.volatility_threshold = 0.03  # 3% daily move = volatile
    
    def classify_regime(self, symbol: str, lookback: int = 100) -> dict:
        """
        Classify current market regime.
        """
        try:
            df = self.exchange.fetch_ohlcv(symbol, '1d', lookback)
            
            if len(df) < 20:
                return {'regime': 'UNKNOWN', 'reason': 'Insufficient data'}
            
            # Calculate features
            features = self._calculate_features(df)
            
            # Classify
            regime, confidence = self._classify(features)
            
            result = {
                'symbol': symbol,
                'regime': regime,
                'confidence': round(confidence, 2),
                'features': features,
                'timestamp': datetime.now().isoformat()
            }
            
            self.current_regime[symbol] = result
            self.regime_history.append(result)
            
            return result
            
        except Exception as e:
            return {'error': str(e)}
    
    def _calculate_features(self, df: pd.DataFrame) -> dict:
        """
        Calculate technical features for classification.
        """
        close = df['close']
        
        # Trend features
        sma_20 = close.rolling(20).mean().iloc[-1]
        sma_50 = close.rolling(50).mean().iloc[-1]
        current = close.iloc[-1]
        
        trend_strength = (current - sma_50) / sma_50 if sma_50 > 0 else 0
        sma_slope = (sma_20 - df['close'].rolling(20).mean().iloc[-10]) / sma_20 if sma_20 > 0 else 0
        
        # Volatility features
        returns = close.pct_change()
        volatility = returns.std()
        recent_volatility = returns.tail(10).std()
        
        # ADX (simplified)
        high_low = df['high'] - df['low']
        adx_proxy = high_low.rolling(14).mean().iloc[-1] / current if current > 0 else 0
        
        # Range features
        range_20 = (df['high'].tail(20).max() - df['low'].tail(20).min()) / current if current > 0 else 0
        
        return {
            'trend_strength': round(trend_strength * 100, 2),
            'sma_slope': round(sma_slope * 100, 2),
            'volatility': round(volatility * 100, 2),
            'recent_volatility': round(recent_volatility * 100, 2),
            'adx_proxy': round(adx_proxy * 100, 2),
            'range_pct': round(range_20 * 100, 2),
            'above_sma20': current > sma_20,
            'above_sma50': current > sma_50
        }
    
    def _classify(self, features: dict) -> Tuple[str, float]:
        """
        Classify regime based on features.
        """
        trend = features['trend_strength']
        vol = features['volatility']
        adx = features['adx_proxy']
        range_pct = features['range_pct']
        
        # High volatility = Volatile regime
        if vol > self.volatility_threshold * 100:
            return 'VOLATILE', 0.8
        
        # Strong uptrend
        if trend > self.trend_threshold * 100 and features['above_sma20'] and features['above_sma50']:
            confidence = min(abs(trend) / 10, 1.0)
            return 'BULL', confidence
        
        # Strong downtrend
        if trend < -self.trend_threshold * 100 and not features['above_sma20'] and not features['above_sma50']:
            confidence = min(abs(trend) / 10, 1.0)
            return 'BEAR', confidence
        
        # Low ADX and small range = Sideways
        if adx < 2 and range_pct < 10:
            return 'SIDEWAYS', 0.7
        
        # Default to sideways with lower confidence
        return 'SIDEWAYS', 0.5
    
    def get_strategy_adjustment(self, regime: str) -> dict:
        """
        Get strategy adjustments for regime.
        """
        adjustments = {
            'BULL': {
                'bias': 'LONG',
                'position_size_mult': 1.2,
                'stop_loss_mult': 1.5,
                'take_profit_mult': 1.5,
                'use_trailing_stop': True,
                'strategies': ['trend_following', 'breakout']
            },
            'BEAR': {
                'bias': 'SHORT',
                'position_size_mult': 0.8,
                'stop_loss_mult': 1.0,
                'take_profit_mult': 1.2,
                'use_trailing_stop': False,
                'strategies': ['short_selling', 'hedging']
            },
            'SIDEWAYS': {
                'bias': 'NEUTRAL',
                'position_size_mult': 0.7,
                'stop_loss_mult': 0.8,
                'take_profit_mult': 0.8,
                'use_trailing_stop': False,
                'strategies': ['mean_reversion', 'grid_trading']
            },
            'VOLATILE': {
                'bias': 'CAUTIOUS',
                'position_size_mult': 0.5,
                'stop_loss_mult': 2.0,
                'take_profit_mult': 2.0,
                'use_trailing_stop': True,
                'strategies': ['scalping', 'options']
            }
        }
        
        return adjustments.get(regime, adjustments['SIDEWAYS'])
    
    def should_trade(self, symbol: str) -> dict:
        """
        Check if conditions favor trading.
        """
        regime = self.classify_regime(symbol)
        
        if 'error' in regime:
            return {'should_trade': True, 'reason': 'Could not classify'}
        
        adjustments = self.get_strategy_adjustment(regime['regime'])
        
        # Reduce trading in volatile periods
        if regime['regime'] == 'VOLATILE':
            return {
                'should_trade': True,
                'caution': True,
                'size_multiplier': 0.5,
                'reason': 'High volatility - reduce size'
            }
        
        return {
            'should_trade': True,
            'bias': adjustments['bias'],
            'size_multiplier': adjustments['position_size_mult']
        }
    
    def get_regime_history(self, symbol: str = None) -> list:
        """
        Get regime classification history.
        """
        if symbol:
            return [r for r in self.regime_history if r.get('symbol') == symbol]
        return self.regime_history[-50:]
    
    def get_all_regimes(self) -> dict:
        """
        Get current regime for all cached symbols.
        """
        return self.current_regime
