import unittest
from unittest.mock import MagicMock, patch
import pandas as pd
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.bot import BotEngine
from src.exchange_manager import ExchangeManager
from src.strategies.strategy_engine import StrategyEngine

class TestIntegration(unittest.TestCase):
    def setUp(self):
        """Setup mock environment"""
        self.mock_settings = MagicMock()
        
        def get_setting_side_effect(key):
            if key == 'MIN_CONFLUENCE': return "2"
            return "True"
            
        self.mock_settings.get.side_effect = get_setting_side_effect
        
        # Mock API Keys to prevent real connection attempt logic failure if keys missing
        with patch.dict(os.environ, {"API_KEY": "test", "SECRET_KEY": "test", "DRY_RUN_MODE": "True"}):
            with patch('src.bot.ExchangeManager') as MockExchange:
                self.bot = BotEngine()
                self.bot.exchange = MockExchange.return_value
                # Verify Strategy Engine received settings
                self.assertIsNotNone(self.bot.strategy_engine.settings)

    @patch('src.strategies.strategy_engine.MLSignalScorer')
    @patch('src.strategies.strategy_engine.AstroLogic')
    def test_strategy_engine_sniper_mode(self, MockAstro, MockML):
        """Test that Sniper Mode rejects weak signals and accepts strong ones (with AI)"""
        # Setup Mocks
        mock_ml_instance = MockML.return_value
        mock_astro = MockAstro
        
        se = StrategyEngine(self.mock_settings)

        # Create a Mock DataFrame with mixed signals
        data = {
            'timestamp': [1, 2, 3],
            'open': [100, 101, 102],
            'high': [105, 106, 107],
            'low': [99, 100, 101],
            'close': [104, 105, 106],
            'volume': [1000, 1100, 1200],
            'EMA_20': [100, 101, 102],
            'EMA_50': [90, 91, 92], # Bullish Trend
            'RSI': [40, 50, 60], # Neutral RSI
            'ADX': [30, 30, 30], # Strong Trend
            'BOS_Bullish': [0, 0, 1], 
            'VOL_SPIKE': [0, 0, 1]
        }
        df = pd.DataFrame(data)
        
        # Case 1: Weak Technicals + Neutral AI (Should be NEUTRAL)
        mock_ml_instance.predict.return_value = {'score': 0.5} # Neutral
        mock_astro.get_lunar_phase.return_value = "Quarter Moon" # Neutral

        df_weak = df.copy()
        df_weak.loc[2, 'BOS_Bullish'] = 0
        df_weak.loc[2, 'VOL_SPIKE'] = 0
        
        res_weak = se.evaluate(df_weak, trend_bullish_4h=True, trend_bearish_4h=False)
        self.assertEqual(res_weak['signal'], "NEUTRAL", "Weak signal should be rejected")
        
        # Case 2: Strong Signal + AI Boost (Should be BUY)
        mock_ml_instance.predict.return_value = {'score': 0.8} # High Confidence
        mock_astro.get_lunar_phase.return_value = "New Moon" # Bullish

        df_strong = df.copy() 
        df_strong.loc[2, 'CDL_ENGULFING'] = 100 
        df_strong.loc[2, 'Near_Support'] = 1 
        
        res_strong = se.evaluate(df_strong, trend_bullish_4h=True, trend_bearish_4h=False)
        
        if res_strong['signal'] != "BUY":
            print(f"Failed Strong Signal Check. Reason: {res_strong['reason']}")
            
        self.assertEqual(res_strong['signal'], "BUY", "Strong signal + AI should be BUY")
        
        # Check for substrings
        reasons = res_strong['reasons_bullish']
        self.assertTrue(any("AI Model" in r for r in reasons), f"AI reason missing in {reasons}")
        self.assertTrue(any("New Moon" in r for r in reasons), f"Astro reason missing in {reasons}")
        


        
        # Test 3: Hammer Pattern
        df_hammer = df.copy()
        df_hammer.loc[2, 'CDL_HAMMER'] = True
        
        res_hammer = se.evaluate(df_hammer, trend_bullish_4h=True, trend_bearish_4h=False)
        self.assertIn("Bullish Hammer", res_hammer['reasons_bullish'])

        # Test 4: Institutional Short Squeeze (Funding < 0, High Shorts)
        # We pass this via feature_flags
        feature_flags_squeeze = {
            'deriv_score': {'bias': 'BULLISH', 'reason': 'Negative Funding'},
            'liq_analysis': {'signal': 'BUY', 'reason': 'Shorts at Risk'}
        }
        
        # Even with weak technicals, strong institutional squeeze might trigger Buy or at least elevate score
        res_squeeze = se.evaluate(df_weak, trend_bullish_4h=True, trend_bearish_4h=False, feature_flags=feature_flags_squeeze)
        
        # Should detect the institutional reason
        self.assertIn("Institutions Bullish: Negative Funding", res_squeeze['reasons_bullish'])
        self.assertIn("Short Squeeze Risk: Shorts at Risk", res_squeeze['reasons_bullish'])

    def test_scanner_integration(self):
        """Test Scanner Filters logic (Mocked Exchange)"""
        # Mock the fetch_tickers return
        mock_tickers = {
            'BTC/USDT': {'symbol': 'BTC/USDT', 'last': 50000, 'quoteVolume': 1000000},
            'ETH/USDT': {'symbol': 'ETH/USDT', 'last': 3000, 'quoteVolume': 500000},
            'TINY/USDT': {'symbol': 'TINY/USDT', 'last': 0.0001, 'quoteVolume': 100}, # Should be filtered by volume or min price
            'EXPENSIVE/USDT': {'symbol': 'EXPENSIVE/USDT', 'last': 2000000, 'quoteVolume': 500} # Should be filtered by max price
        }
        self.bot.exchange.exchange.fetch_tickers.return_value = mock_tickers
        self.bot.exchange.exchange.load_markets.return_value = True
        
        # Test standard fetch
        # We need to call the real get_top_symbols, but self.bot.exchange is a Mock object
        # which means get_top_symbols is also mocked unless we used spec or wraps.
        # Ideally we should instantiate a real ExchangeManager with a mocked inner ccxt exchange.
        
        real_em = ExchangeManager('binance')
        real_em.exchange = MagicMock()
        real_em.exchange.fetch_tickers.return_value = mock_tickers
        
        # Filter: Min $1000
        syms = real_em.get_top_symbols(limit=10, min_price=1000, max_price=100000)
        self.assertIn('BTC/USDT', syms)
        self.assertIn('ETH/USDT', syms)
        self.assertNotIn('TINY/USDT', syms)
        self.assertNotIn('EXPENSIVE/USDT', syms)

if __name__ == '__main__':
    unittest.main()
