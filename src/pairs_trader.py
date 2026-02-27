"""
Pairs Trading / Statistical Arbitrage
Trade correlated pairs for mean reversion.
"""
import numpy as np
import pandas as pd
from datetime import datetime
from typing import List, Tuple
import statsmodels.api as sm
from statsmodels.tsa.stattools import coint

class PairsTrader:
    """
    Statistical arbitrage through pairs trading.
    Features:
    - Cointegration testing
    - Spread trading
    - Mean reversion signals
    """
    
    def __init__(self, exchange=None):
        self.exchange = exchange
        
        # Active pairs
        self.pairs: List[dict] = []
        
        # Trade history
        self.trades: List[dict] = []
        
        # Settings
        self.zscore_entry = 2.0     # Enter at 2 std deviations
        self.zscore_exit = 0.5     # Exit at 0.5 std
        self.lookback = 60         # 60 periods for calculations
    
    def find_cointegrated_pairs(self, symbols: List[str], 
                                 min_correlation: float = 0.7) -> List[dict]:
        """
        Find pairs with high correlation/cointegration.
        """
        pairs = []
        
        # Get price data for all symbols
        prices = {}
        for symbol in symbols:
            try:
                df = self.exchange.fetch_ohlcv(symbol, '1h', 100)
                prices[symbol] = df['close'].values
            except:
                continue
        
        # Test all combinations
        tested_symbols = list(prices.keys())
        
        for i, sym1 in enumerate(tested_symbols):
            for sym2 in tested_symbols[i+1:]:
                # Calculate correlation
                if len(prices[sym1]) != len(prices[sym2]):
                    continue
                
                corr = np.corrcoef(prices[sym1], prices[sym2])[0, 1]
                
                if abs(corr) >= min_correlation:
                    pairs.append({
                        'pair': f"{sym1}/{sym2}",
                        'symbol1': sym1,
                        'symbol2': sym2,
                        'correlation': round(corr, 4),
                        'cointegrated': self._test_cointegration(prices[sym1], prices[sym2])
                    })
        
        return sorted(pairs, key=lambda x: abs(x['correlation']), reverse=True)
    
    def _test_cointegration(self, series1: np.ndarray, series2: np.ndarray) -> bool:
        """
        True Engle-Granger Cointegration test using statsmodels.
        Checks if the spread between two price series is stationary over time.
        """
        try:
            # Perform cointegration test
            score, pvalue, _ = coint(series1, series2)
            
            # P-value < 0.05 means we reject the null hypothesis of no cointegration.
            # Thus, the pair IS cointegrated (spread is mean-reverting).
            return pvalue < 0.05
            
        except Exception as e:
            print(f"[PAIRS] Cointegration test failed: {e}")
            return False
    
    def calculate_spread(self, symbol1: str, symbol2: str) -> dict:
        """
        Calculate current spread and z-score.
        """
        try:
            df1 = self.exchange.fetch_ohlcv(symbol1, '1h', self.lookback)
            df2 = self.exchange.fetch_ohlcv(symbol2, '1h', self.lookback)
            
            if len(df1) < self.lookback or len(df2) < self.lookback:
                return {'error': 'Insufficient data'}
            
            prices1 = df1['close'].values
            prices2 = df2['close'].values
            
            # Calculate ratio spread
            ratio = prices1 / prices2
            spread = ratio - np.mean(ratio)
            
            current_spread = spread[-1]
            spread_std = np.std(spread)
            zscore = current_spread / spread_std if spread_std > 0 else 0
            
            return {
                'pair': f"{symbol1}/{symbol2}",
                'current_ratio': round(ratio[-1], 6),
                'mean_ratio': round(np.mean(ratio), 6),
                'spread': round(current_spread, 6),
                'zscore': round(zscore, 2),
                'signal': self._get_signal(zscore)
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def _get_signal(self, zscore: float) -> str:
        """
        Get trading signal from z-score.
        """
        if zscore > self.zscore_entry:
            return 'SHORT_SPREAD'  # Sell symbol1, buy symbol2
        elif zscore < -self.zscore_entry:
            return 'LONG_SPREAD'   # Buy symbol1, sell symbol2
        elif abs(zscore) < self.zscore_exit:
            return 'EXIT'
        else:
            return 'HOLD'
    
    def add_pair(self, symbol1: str, symbol2: str):
        """
        Add a pair to monitor.
        """
        pair_id = f"{symbol1}_{symbol2}"
        
        self.pairs.append({
            'id': pair_id,
            'symbol1': symbol1,
            'symbol2': symbol2,
            'position': None,
            'added': datetime.now().isoformat()
        })
    
    def execute_spread_trade(self, symbol1: str, symbol2: str, 
                             direction: str, amount_usd: float) -> dict:
        """
        Execute a market-neutral spread trade.
        direction: 
        'LONG_SPREAD' -> Symbol1 is undervalued (Buy S1, Sell/Short S2)
        'SHORT_SPREAD' -> Symbol1 is overvalued (Sell/Short S1, Buy S2)
        """
        try:
            # Must use the new Async Wrapper from ExchangeManager
            price1 = self.exchange.get_market_price(symbol1)
            price2 = self.exchange.get_market_price(symbol2)
            
            if not price1 or not price2:
                return {'error': 'Failed to fetch live prices for execution'}
            
            # Split USD allocation equally between both legs
            amount1 = (amount_usd / 2) / price1
            amount2 = (amount_usd / 2) / price2
            
            order1, order2 = None, None
            
            if direction == 'LONG_SPREAD':
                # Long Symbol 1, Short Symbol 2
                print(f"[PAIRS] Executing LONG SPREAD: BUY {amount1:.4f} {symbol1} | SELL {amount2:.4f} {symbol2}")
                order1 = self.exchange.place_order(symbol1, 'buy', amount1)
                order2 = self.exchange.place_order(symbol2, 'sell', amount2)
                
            elif direction == 'SHORT_SPREAD':
                # Short Symbol 1, Long Symbol 2
                print(f"[PAIRS] Executing SHORT SPREAD: SELL {amount1:.4f} {symbol1} | BUY {amount2:.4f} {symbol2}")
                order1 = self.exchange.place_order(symbol1, 'sell', amount1)
                order2 = self.exchange.place_order(symbol2, 'buy', amount2)
            
            trade = {
                'pair': f"{symbol1}/{symbol2}",
                'direction': direction,
                'amount_usd': amount_usd,
                'order1': order1.get('id') if order1 else None,
                'order2': order2.get('id') if order2 else None,
                'time': datetime.now().isoformat()
            }
            
            self.trades.append(trade)
            return {'success': True, 'trade': trade}
            
        except Exception as e:
            return {'error': str(e)}
    
    def get_all_signals(self) -> List[dict]:
        """
        Get signals for all monitored pairs.
        """
        signals = []
        
        for pair in self.pairs:
            spread = self.calculate_spread(pair['symbol1'], pair['symbol2'])
            if 'error' not in spread:
                signals.append(spread)
        
        return signals
    
    def get_best_opportunities(self) -> List[dict]:
        """
        Get best trading opportunities (highest z-scores).
        """
        signals = self.get_all_signals()
        
        # Filter for actionable signals
        opportunities = [s for s in signals if s['signal'] in ['LONG_SPREAD', 'SHORT_SPREAD']]
        
        return sorted(opportunities, key=lambda x: abs(x['zscore']), reverse=True)
