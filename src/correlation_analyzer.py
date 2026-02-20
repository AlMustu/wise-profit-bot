"""
Correlation Matrix Analyzer
Avoids holding highly correlated positions for diversification.
"""
import numpy as np
import pandas as pd
from src.exchange_manager import ExchangeManager


class CorrelationAnalyzer:
    """
    Analyzes correlations between crypto assets for portfolio diversification.
    """
    
    def __init__(self, exchange: ExchangeManager):
        self.exchange = exchange
        
        # Correlation thresholds
        self.high_correlation = 0.8   # Too similar - avoid
        self.low_correlation = 0.3    # Good for diversification
    
    def get_price_history(self, symbol: str, timeframe: str = '1d', limit: int = 30) -> pd.Series:
        """
        Get closing price history for a symbol.
        """
        try:
            df = self.exchange.fetch_ohlcv(symbol, timeframe, limit)
            if df.empty:
                return pd.Series()
            return df['close']
        except:
            return pd.Series()
    
    def calculate_correlation(self, symbol1: str, symbol2: str, timeframe: str = '1d') -> float:
        """
        Calculate correlation between two symbols.
        """
        prices1 = self.get_price_history(symbol1, timeframe)
        prices2 = self.get_price_history(symbol2, timeframe)
        
        if prices1.empty or prices2.empty:
            return 0
        
        # Align lengths
        min_len = min(len(prices1), len(prices2))
        prices1 = prices1.tail(min_len).values
        prices2 = prices2.tail(min_len).values
        
        # Calculate returns
        returns1 = np.diff(prices1) / prices1[:-1]
        returns2 = np.diff(prices2) / prices2[:-1]
        
        # Pearson correlation
        if len(returns1) < 5:
            return 0
        
        correlation = np.corrcoef(returns1, returns2)[0, 1]
        return round(correlation, 3)
    
    def build_correlation_matrix(self, symbols: list, timeframe: str = '1d') -> pd.DataFrame:
        """
        Build full correlation matrix for symbols.
        """
        n = len(symbols)
        matrix = np.zeros((n, n))
        
        # Fetch all price data first
        price_data = {}
        for symbol in symbols:
            prices = self.get_price_history(symbol, timeframe)
            if not prices.empty:
                price_data[symbol] = prices
        
        # Calculate correlations
        for i, sym1 in enumerate(symbols):
            for j, sym2 in enumerate(symbols):
                if i == j:
                    matrix[i, j] = 1.0
                elif i < j:
                    corr = self.calculate_correlation(sym1, sym2, timeframe)
                    matrix[i, j] = corr
                    matrix[j, i] = corr
        
        return pd.DataFrame(matrix, index=symbols, columns=symbols)
    
    def find_highly_correlated(self, symbols: list) -> list:
        """
        Find pairs of highly correlated assets.
        """
        matrix = self.build_correlation_matrix(symbols)
        
        correlated_pairs = []
        
        for i, sym1 in enumerate(symbols):
            for j, sym2 in enumerate(symbols):
                if i < j:
                    corr = matrix.iloc[i, j]
                    if corr > self.high_correlation:
                        correlated_pairs.append({
                            'pair': (sym1, sym2),
                            'correlation': corr,
                            'warning': 'Too similar - diversify'
                        })
        
        return correlated_pairs
    
    def find_diversifying_assets(self, base_symbol: str, candidates: list) -> list:
        """
        Find assets with low correlation to base symbol for diversification.
        """
        results = []
        
        for candidate in candidates:
            if candidate == base_symbol:
                continue
            
            corr = self.calculate_correlation(base_symbol, candidate)
            
            results.append({
                'symbol': candidate,
                'correlation': corr,
                'diversification': 'GOOD' if corr < self.low_correlation else 'MODERATE' if corr < self.high_correlation else 'POOR'
            })
        
        # Sort by lowest correlation
        results.sort(key=lambda x: x['correlation'])
        
        return results
    
    def check_portfolio_concentration(self, positions: list) -> dict:
        """
        Check if portfolio is too concentrated in correlated assets.
        
        Args:
            positions: List of symbols currently held
        """
        if len(positions) < 2:
            return {'concentrated': False, 'warnings': []}
        
        correlated = self.find_highly_correlated(positions)
        
        warnings = []
        for pair in correlated:
            warnings.append(
                f"{pair['pair'][0]} and {pair['pair'][1]} have {pair['correlation']:.0%} correlation"
            )
        
        return {
            'concentrated': len(correlated) > 0,
            'correlated_pairs': correlated,
            'warnings': warnings,
            'recommendation': 'Reduce exposure to similar assets' if correlated else 'Portfolio is diversified'
        }
    
    def should_add_position(self, new_symbol: str, current_positions: list) -> dict:
        """
        Check if adding a new position would reduce diversification.
        """
        if not current_positions:
            return {'add': True, 'reason': 'First position'}
        
        # Check correlation with all current positions
        correlations = []
        high_corr_with = []
        
        for pos in current_positions:
            corr = self.calculate_correlation(new_symbol, pos)
            correlations.append(corr)
            
            if corr > self.high_correlation:
                high_corr_with.append({'symbol': pos, 'correlation': corr})
        
        avg_correlation = np.mean(correlations) if correlations else 0
        
        if high_corr_with:
            return {
                'add': False,
                'reason': f"High correlation with existing positions",
                'conflicts': high_corr_with,
                'avg_correlation': avg_correlation
            }
        
        return {
            'add': True,
            'reason': 'Good diversification',
            'avg_correlation': avg_correlation
        }
    
    def get_sector_correlations(self) -> dict:
        """
        Get typical correlations between crypto sectors.
        """
        # Pre-defined sector correlations (based on historical data)
        return {
            'BTC_dominance': {
                'description': 'BTC usually leads the market',
                'typical_correlation': 0.85
            },
            'large_caps': {
                'assets': ['BTC', 'ETH', 'BNB'],
                'internal_correlation': 0.75
            },
            'defi': {
                'assets': ['AAVE', 'UNI', 'COMP', 'MKR'],
                'internal_correlation': 0.80
            },
            'layer2': {
                'assets': ['MATIC', 'ARB', 'OP'],
                'internal_correlation': 0.70
            },
            'meme': {
                'assets': ['DOGE', 'SHIB', 'PEPE'],
                'internal_correlation': 0.85
            }
        }
