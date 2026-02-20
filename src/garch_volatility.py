"""
GARCH Volatility Model
Predict future volatility clusters using Generalized Autoregressive Conditional Heteroskedasticity.
"""
import numpy as np
from typing import Dict, List, Optional, Tuple
from datetime import datetime


class GARCHModel:
    """
    GARCH(1,1) model for volatility forecasting.
    Features:
    - Volatility clustering detection
    - Forward volatility projection
    - VaR (Value at Risk) calculation
    - Regime-dependent position sizing
    """
    
    def __init__(self):
        # GARCH(1,1) parameters (can be fitted)
        self.omega = 0.00001   # Base variance
        self.alpha = 0.1       # ARCH term weight
        self.beta = 0.85       # GARCH term weight
        
        # Model state
        self.current_variance = None
        self.variance_history: List[float] = []
        self.fitted = False
        
        # Settings
        self.min_data_points = 100
        self.forecast_horizon = 10  # periods ahead
    
    def fit(self, returns: List[float]) -> Dict:
        """
        Fit GARCH(1,1) model to return data.
        Uses simplified estimation (for production, use arch package).
        """
        if len(returns) < self.min_data_points:
            return {'error': f'Need {self.min_data_points}+ data points'}
        
        returns = np.array(returns)
        
        # Initial variance estimate
        unconditional_var = np.var(returns)
        
        # Simplified parameter estimation using method of moments
        # In production, use MLE via arch package
        squared_returns = returns ** 2
        
        # Estimate ARCH effect (alpha)
        autocorr = np.corrcoef(squared_returns[:-1], squared_returns[1:])[0, 1]
        autocorr = max(0, min(autocorr, 0.99))  # Bound it
        
        # Simple parameter assignment (would be optimized in production)
        self.alpha = min(0.15, max(0.05, autocorr * 0.5))
        self.beta = 0.95 - self.alpha  # Ensure stationarity
        self.omega = unconditional_var * (1 - self.alpha - self.beta)
        
        self.fitted = True
        self.current_variance = unconditional_var
        
        return {
            'fitted': True,
            'omega': round(self.omega, 8),
            'alpha': round(self.alpha, 4),
            'beta': round(self.beta, 4),
            'persistence': round(self.alpha + self.beta, 4),
            'unconditional_vol': round(np.sqrt(unconditional_var) * 100 * np.sqrt(252), 2)
        }
    
    def update(self, new_return: float) -> float:
        """
        Update variance estimate with new return observation.
        """
        if self.current_variance is None:
            self.current_variance = new_return ** 2
        
        # GARCH(1,1) update equation
        new_variance = (
            self.omega + 
            self.alpha * (new_return ** 2) + 
            self.beta * self.current_variance
        )
        
        self.current_variance = new_variance
        self.variance_history.append(new_variance)
        
        # Keep history bounded
        if len(self.variance_history) > 1000:
            self.variance_history = self.variance_history[-1000:]
        
        return new_variance
    
    def forecast(self, steps: int = 10) -> Dict:
        """
        Forecast future volatility.
        """
        if self.current_variance is None:
            return {'error': 'Model not initialized'}
        
        forecasts = []
        var_t = self.current_variance
        
        # Unconditional variance (long-run)
        unconditional_var = self.omega / (1 - self.alpha - self.beta)
        
        for h in range(1, steps + 1):
            # Multi-step ahead forecast
            if h == 1:
                forecast_var = (
                    self.omega + 
                    (self.alpha + self.beta) * var_t
                )
            else:
                # Mean reverting forecast
                persistence = self.alpha + self.beta
                forecast_var = (
                    unconditional_var + 
                    (persistence ** h) * (var_t - unconditional_var)
                )
            
            forecasts.append({
                'step': h,
                'variance': forecast_var,
                'volatility': np.sqrt(forecast_var),
                'annualized_vol': round(np.sqrt(forecast_var) * 100 * np.sqrt(252), 2)
            })
        
        return {
            'current_variance': self.current_variance,
            'current_vol_annualized': round(np.sqrt(self.current_variance) * 100 * np.sqrt(252), 2),
            'unconditional_vol': round(np.sqrt(unconditional_var) * 100 * np.sqrt(252), 2),
            'forecasts': forecasts,
            'vol_trend': 'INCREASING' if forecasts[-1]['variance'] > self.current_variance else 'DECREASING'
        }
    
    def calculate_var(self, position_value: float, confidence: float = 0.95) -> Dict:
        """
        Calculate Value at Risk using GARCH volatility.
        """
        if self.current_variance is None:
            return {'error': 'Model not initialized'}
        
        # Z-score for confidence level
        z_scores = {0.90: 1.28, 0.95: 1.65, 0.99: 2.33}
        z = z_scores.get(confidence, 1.65)
        
        # Daily volatility
        daily_vol = np.sqrt(self.current_variance)
        
        # VaR calculation
        var_1d = position_value * z * daily_vol
        var_5d = var_1d * np.sqrt(5)
        var_10d = var_1d * np.sqrt(10)
        
        return {
            'position_value': position_value,
            'confidence_level': confidence,
            'daily_volatility': round(daily_vol * 100, 2),
            'var_1_day': round(var_1d, 2),
            'var_5_day': round(var_5d, 2),
            'var_10_day': round(var_10d, 2),
            'interpretation': f'With {confidence*100}% confidence, max 1-day loss is ${var_1d:.2f}'
        }
    
    def detect_vol_regime(self) -> Dict:
        """
        Detect current volatility regime.
        """
        if len(self.variance_history) < 20:
            return {'regime': 'UNKNOWN', 'reason': 'Insufficient history'}
        
        recent_var = np.mean(self.variance_history[-10:])
        historical_var = np.mean(self.variance_history[-100:]) if len(self.variance_history) >= 100 else np.mean(self.variance_history)
        
        vol_ratio = recent_var / historical_var if historical_var > 0 else 1.0
        
        if vol_ratio > 2.0:
            regime = 'EXTREME'
            position_adjustment = 0.25  # Quarter normal size
        elif vol_ratio > 1.5:
            regime = 'HIGH'
            position_adjustment = 0.5
        elif vol_ratio > 1.0:
            regime = 'ELEVATED'
            position_adjustment = 0.75
        elif vol_ratio > 0.7:
            regime = 'NORMAL'
            position_adjustment = 1.0
        else:
            regime = 'LOW'
            position_adjustment = 1.25  # Can size up slightly
        
        return {
            'regime': regime,
            'vol_ratio': round(vol_ratio, 2),
            'recent_vol': round(np.sqrt(recent_var) * 100, 2),
            'historical_vol': round(np.sqrt(historical_var) * 100, 2),
            'position_size_multiplier': position_adjustment,
            'stop_loss_multiplier': round(np.sqrt(vol_ratio), 2)
        }
    
    def analyze(self, close_prices: List[float]) -> Dict:
        """
        Full GARCH analysis on price series.
        """
        if len(close_prices) < self.min_data_points:
            return {'error': f'Need {self.min_data_points}+ prices'}
        
        # Calculate returns
        prices = np.array(close_prices)
        returns = np.diff(np.log(prices))
        
        # Fit model
        fit_result = self.fit(returns.tolist())
        
        if not self.fitted:
            return fit_result
        
        # Update with recent returns
        for r in returns[-20:]:
            self.update(r)
        
        # Get all analyses
        forecast = self.forecast(self.forecast_horizon)
        regime = self.detect_vol_regime()
        
        # Generate signal
        if regime['regime'] in ['EXTREME', 'HIGH']:
            signal = 'REDUCE_EXPOSURE'
            reason = 'High volatility regime - reduce position sizes'
        elif regime['regime'] == 'LOW':
            signal = 'NORMAL_OR_INCREASE'
            reason = 'Low volatility - opportunities may arise'
        else:
            signal = 'NORMAL'
            reason = 'Volatility within normal range'
        
        return {
            'model_params': fit_result,
            'current_vol_annualized': forecast.get('current_vol_annualized'),
            'vol_forecast': forecast,
            'regime': regime,
            'signal': signal,
            'signal_reason': reason,
            'timestamp': datetime.now().isoformat()
        }
    
    def get_position_size_adjustment(self, base_size: float) -> Dict:
        """
        Adjust position size based on current volatility.
        """
        regime = self.detect_vol_regime()
        multiplier = regime.get('position_size_multiplier', 1.0)
        
        adjusted_size = base_size * multiplier
        
        return {
            'base_size': base_size,
            'adjusted_size': round(adjusted_size, 4),
            'multiplier': multiplier,
            'vol_regime': regime.get('regime'),
            'reason': f"Volatility is {regime.get('regime', 'UNKNOWN').lower()}"
        }
