"""
Portfolio Optimization using Modern Portfolio Theory
Implements Markowitz Mean-Variance Optimization for optimal asset allocation.
"""
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from src.exchange_manager import ExchangeManager


class PortfolioOptimizer:
    """
    Optimizes portfolio allocation using Modern Portfolio Theory.
    Finds the optimal balance between risk and return.
    """
    
    def __init__(self, exchange: ExchangeManager):
        self.exchange = exchange
        
        # Risk-free rate (annual)
        self.risk_free_rate = 0.05  # 5%
        
        # Constraints
        self.min_weight = 0.05  # 5% minimum per asset
        self.max_weight = 0.40  # 40% maximum per asset
    
    def get_returns_data(self, symbols: list, days: int = 90) -> pd.DataFrame:
        """
        Fetch daily returns for assets.
        """
        returns_data = {}
        
        for symbol in symbols:
            try:
                df = self.exchange.fetch_ohlcv(symbol, '1d', days)
                if not df.empty:
                    returns = df['close'].pct_change().dropna()
                    returns_data[symbol] = returns.values
            except:
                continue
        
        if not returns_data:
            return pd.DataFrame()
        
        # Align all returns to same length
        min_len = min(len(r) for r in returns_data.values())
        aligned = {k: v[-min_len:] for k, v in returns_data.items()}
        
        return pd.DataFrame(aligned)
    
    def calculate_portfolio_stats(self, weights: np.ndarray, returns: pd.DataFrame) -> tuple:
        """
        Calculate portfolio expected return and volatility.
        """
        # Mean returns (annualized)
        mean_returns = returns.mean() * 365
        
        # Covariance matrix (annualized)
        cov_matrix = returns.cov() * 365
        
        # Portfolio return
        portfolio_return = np.sum(mean_returns * weights)
        
        # Portfolio volatility
        portfolio_volatility = np.sqrt(np.dot(weights.T, np.dot(cov_matrix, weights)))
        
        return portfolio_return, portfolio_volatility
    
    def sharpe_ratio(self, weights: np.ndarray, returns: pd.DataFrame) -> float:
        """
        Calculate Sharpe ratio (negative for minimization).
        """
        p_return, p_volatility = self.calculate_portfolio_stats(weights, returns)
        
        if p_volatility == 0:
            return 0
        
        return -(p_return - self.risk_free_rate) / p_volatility
    
    def optimize_sharpe(self, symbols: list) -> dict:
        """
        Find portfolio weights that maximize Sharpe ratio.
        """
        returns = self.get_returns_data(symbols)
        
        if returns.empty or len(returns.columns) < 2:
            # Return equal weights
            n = len(symbols)
            return {s: 1/n for s in symbols}
        
        n_assets = len(returns.columns)
        
        # Initial guess (equal weights)
        init_weights = np.array([1/n_assets] * n_assets)
        
        # Constraints
        constraints = [
            {'type': 'eq', 'fun': lambda x: np.sum(x) - 1}  # Weights sum to 1
        ]
        
        # Bounds for each weight
        bounds = tuple((self.min_weight, self.max_weight) for _ in range(n_assets))
        
        # Optimize
        try:
            result = minimize(
                self.sharpe_ratio,
                init_weights,
                args=(returns,),
                method='SLSQP',
                bounds=bounds,
                constraints=constraints
            )
            
            optimal_weights = result.x
        except:
            optimal_weights = init_weights
        
        # Create result dict
        allocations = {}
        for i, symbol in enumerate(returns.columns):
            allocations[symbol] = round(optimal_weights[i], 4)
        
        # Calculate stats for optimal portfolio
        p_return, p_volatility = self.calculate_portfolio_stats(optimal_weights, returns)
        sharpe = (p_return - self.risk_free_rate) / p_volatility if p_volatility > 0 else 0
        
        return {
            'allocations': allocations,
            'expected_return': round(p_return * 100, 2),
            'volatility': round(p_volatility * 100, 2),
            'sharpe_ratio': round(sharpe, 2)
        }
    
    def optimize_min_volatility(self, symbols: list) -> dict:
        """
        Find minimum volatility portfolio.
        """
        returns = self.get_returns_data(symbols)
        
        if returns.empty:
            n = len(symbols)
            return {'allocations': {s: 1/n for s in symbols}}
        
        n_assets = len(returns.columns)
        
        def portfolio_volatility(weights):
            _, vol = self.calculate_portfolio_stats(weights, returns)
            return vol
        
        init_weights = np.array([1/n_assets] * n_assets)
        
        constraints = [{'type': 'eq', 'fun': lambda x: np.sum(x) - 1}]
        bounds = tuple((self.min_weight, self.max_weight) for _ in range(n_assets))
        
        try:
            result = minimize(
                portfolio_volatility,
                init_weights,
                method='SLSQP',
                bounds=bounds,
                constraints=constraints
            )
            optimal_weights = result.x
        except:
            optimal_weights = init_weights
        
        allocations = {}
        for i, symbol in enumerate(returns.columns):
            allocations[symbol] = round(optimal_weights[i], 4)
        
        p_return, p_volatility = self.calculate_portfolio_stats(optimal_weights, returns)
        
        return {
            'allocations': allocations,
            'expected_return': round(p_return * 100, 2),
            'volatility': round(p_volatility * 100, 2),
            'type': 'minimum_volatility'
        }
    
    def get_efficient_frontier(self, symbols: list, n_points: int = 20) -> list:
        """
        Calculate points on the efficient frontier.
        """
        returns = self.get_returns_data(symbols)
        
        if returns.empty:
            return []
        
        n_assets = len(returns.columns)
        frontier = []
        
        # Get return range
        min_return = returns.mean().min() * 365
        max_return = returns.mean().max() * 365
        
        target_returns = np.linspace(min_return, max_return, n_points)
        
        for target in target_returns:
            def volatility(weights):
                _, vol = self.calculate_portfolio_stats(weights, returns)
                return vol
            
            constraints = [
                {'type': 'eq', 'fun': lambda x: np.sum(x) - 1},
                {'type': 'eq', 'fun': lambda x: np.sum(returns.mean() * 365 * x) - target}
            ]
            bounds = tuple((0.01, 0.5) for _ in range(n_assets))
            
            try:
                result = minimize(
                    volatility,
                    np.array([1/n_assets] * n_assets),
                    method='SLSQP',
                    bounds=bounds,
                    constraints=constraints
                )
                
                if result.success:
                    _, vol = self.calculate_portfolio_stats(result.x, returns)
                    frontier.append({
                        'return': round(target * 100, 2),
                        'volatility': round(vol * 100, 2)
                    })
            except:
                continue
        
        return frontier
    
    def get_optimal_allocation(self, symbols: list, risk_tolerance: str = 'moderate') -> dict:
        """
        Get optimal allocation based on risk tolerance.
        
        Args:
            symbols: List of trading pairs
            risk_tolerance: 'conservative', 'moderate', 'aggressive'
        """
        if risk_tolerance == 'conservative':
            result = self.optimize_min_volatility(symbols)
        elif risk_tolerance == 'aggressive':
            result = self.optimize_sharpe(symbols)
            # Increase weight on higher-return assets
        else:
            result = self.optimize_sharpe(symbols)
        
        result['risk_tolerance'] = risk_tolerance
        return result
    
    def rebalance_needed(self, current_weights: dict, target_weights: dict, 
                         threshold: float = 0.05) -> dict:
        """
        Check if rebalancing is needed.
        """
        trades_needed = []
        
        for symbol, target in target_weights.items():
            current = current_weights.get(symbol, 0)
            diff = target - current
            
            if abs(diff) > threshold:
                trades_needed.append({
                    'symbol': symbol,
                    'action': 'BUY' if diff > 0 else 'SELL',
                    'weight_change': round(diff, 4)
                })
        
        return {
            'rebalance_needed': len(trades_needed) > 0,
            'trades': trades_needed
        }
