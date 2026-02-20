"""
Macro Correlation Analyzer
Track correlation between crypto and traditional markets (S&P 500, DXY, Gold).
"""
import requests
import numpy as np
from typing import Dict, List, Optional
from datetime import datetime, timedelta


class MacroCorrelation:
    """
    Analyzes correlation between crypto and macro assets.
    Features:
    - Real-time macro data fetching
    - Rolling correlation calculation
    - Regime-based correlation shifts
    - Trading signal based on divergences
    """
    
    def __init__(self):
        # Macro assets to track
        self.macro_assets = {
            'SPY': {'name': 'S&P 500 ETF', 'type': 'equity'},
            'QQQ': {'name': 'Nasdaq 100 ETF', 'type': 'equity'},
            'DXY': {'name': 'Dollar Index', 'type': 'currency'},
            'GLD': {'name': 'Gold ETF', 'type': 'commodity'},
            'TLT': {'name': '20+ Year Treasury', 'type': 'bond'},
        }
        
        # Expected correlations (historical norms)
        self.expected_correlations = {
            'BTC_SPY': 0.60,   # BTC positively correlated with risk assets
            'BTC_DXY': -0.50,  # BTC negatively correlated with dollar
            'BTC_GLD': 0.30,   # BTC somewhat correlated with gold
            'ETH_SPY': 0.65,   # ETH more correlated with risk
        }
        
        # Data cache
        self.price_cache: Dict[str, List] = {}
        self.correlation_cache: Dict[str, float] = {}
        self.last_update: Optional[datetime] = None
        
        # Settings
        self.correlation_lookback = 30  # days
        self.divergence_threshold = 0.3  # 30% deviation from expected
    
    def fetch_macro_data(self) -> Dict:
        """
        Fetch macro market data.
        """
        data = {}
        
        try:
            # Using free Yahoo Finance endpoint (limited)
            for symbol in ['SPY', 'QQQ', 'GLD']:
                try:
                    # In production, use proper API (Alpha Vantage, IEX, etc.)
                    # This is a simplified example
                    response = requests.get(
                        f'https://query1.finance.yahoo.com/v8/finance/chart/{symbol}',
                        params={'interval': '1d', 'range': '1mo'},
                        headers={'User-Agent': 'Mozilla/5.0'},
                        timeout=10
                    )
                    
                    if response.status_code == 200:
                        chart = response.json()['chart']['result'][0]
                        closes = chart['indicators']['quote'][0]['close']
                        data[symbol] = {
                            'prices': [p for p in closes if p is not None],
                            'current': closes[-1] if closes else None,
                            'change_pct': self._calc_change(closes)
                        }
                except:
                    pass
            
            # DXY approximation (inverse of EUR/USD)
            data['DXY'] = self._fetch_dxy()
            
            self.last_update = datetime.now()
            
        except Exception as e:
            print(f"[MACRO] Error fetching data: {e}")
        
        return data
    
    def _fetch_dxy(self) -> Dict:
        """
        Approximate DXY from EUR/USD (DXY is ~57% EUR weighted).
        """
        try:
            # Use a forex API or approximate
            # Returning mock data for now
            return {
                'current': 104.5,
                'change_pct': -0.2,
                'trend': 'NEUTRAL'
            }
        except:
            return {'current': 104.0, 'change_pct': 0}
    
    def _calc_change(self, prices: list) -> float:
        """Calculate percentage change."""
        if len(prices) < 2:
            return 0
        return ((prices[-1] / prices[0]) - 1) * 100 if prices[0] else 0
    
    def calculate_correlation(self, crypto_prices: list, macro_prices: list) -> float:
        """
        Calculate rolling correlation between two price series.
        """
        if len(crypto_prices) < 10 or len(macro_prices) < 10:
            return 0.0
        
        # Align lengths
        min_len = min(len(crypto_prices), len(macro_prices))
        crypto = np.array(crypto_prices[-min_len:])
        macro = np.array(macro_prices[-min_len:])
        
        # Calculate returns
        crypto_returns = np.diff(np.log(crypto))
        macro_returns = np.diff(np.log(macro))
        
        # Pearson correlation
        if len(crypto_returns) > 0 and len(macro_returns) > 0:
            correlation = np.corrcoef(crypto_returns, macro_returns)[0, 1]
            return round(correlation, 3) if not np.isnan(correlation) else 0.0
        
        return 0.0
    
    def analyze_correlations(self, btc_prices: list, eth_prices: list = None) -> Dict:
        """
        Full correlation analysis.
        """
        macro_data = self.fetch_macro_data()
        
        results = {
            'timestamp': datetime.now().isoformat(),
            'correlations': {},
            'divergences': [],
            'regime': 'UNKNOWN'
        }
        
        # Calculate correlations for each macro asset
        for symbol, info in self.macro_assets.items():
            if symbol in macro_data and 'prices' in macro_data[symbol]:
                corr = self.calculate_correlation(btc_prices, macro_data[symbol]['prices'])
                
                results['correlations'][f'BTC_{symbol}'] = {
                    'value': corr,
                    'expected': self.expected_correlations.get(f'BTC_{symbol}', 0),
                    'asset_type': info['type']
                }
                
                # Check for divergences
                expected = self.expected_correlations.get(f'BTC_{symbol}', 0)
                if abs(corr - expected) > self.divergence_threshold:
                    results['divergences'].append({
                        'pair': f'BTC_{symbol}',
                        'actual': corr,
                        'expected': expected,
                        'deviation': round(corr - expected, 3)
                    })
        
        # Determine overall regime
        results['regime'] = self._determine_regime(results['correlations'])
        
        # Trading signal
        results['signal'] = self._generate_signal(results)
        
        return results
    
    def _determine_regime(self, correlations: Dict) -> str:
        """
        Determine the current macro regime.
        """
        btc_spy = correlations.get('BTC_SPY', {}).get('value', 0)
        btc_dxy = correlations.get('BTC_DXY', {}).get('value', 0)
        
        if btc_spy > 0.7:
            return 'RISK_ON'  # BTC moving with stocks
        elif btc_spy < 0.3 and btc_dxy < -0.3:
            return 'DECOUPLED_BULLISH'  # BTC independent, inverse to dollar
        elif btc_dxy > 0:
            return 'RISK_OFF'  # BTC moving with dollar (unusual, flight to safety)
        else:
            return 'TRANSITIONING'
    
    def _generate_signal(self, analysis: Dict) -> Dict:
        """
        Generate trading signal based on macro analysis.
        """
        regime = analysis.get('regime', 'UNKNOWN')
        divergences = analysis.get('divergences', [])
        
        signal = {'direction': 'NEUTRAL', 'confidence': 0.5, 'reasons': []}
        
        if regime == 'RISK_ON':
            signal['direction'] = 'LONG'
            signal['confidence'] = 0.6
            signal['reasons'].append('Risk-on regime - BTC following SPY')
        
        elif regime == 'DECOUPLED_BULLISH':
            signal['direction'] = 'LONG'
            signal['confidence'] = 0.7
            signal['reasons'].append('BTC decoupled from equities, inverse to dollar')
        
        elif regime == 'RISK_OFF':
            signal['direction'] = 'SHORT'
            signal['confidence'] = 0.6
            signal['reasons'].append('Risk-off regime detected')
        
        # Adjust for divergences
        for div in divergences:
            signal['reasons'].append(f"Divergence in {div['pair']}: {div['deviation']:+.2f}")
        
        return signal
    
    def get_macro_summary(self) -> Dict:
        """
        Get quick summary of macro conditions.
        """
        try:
            data = self.fetch_macro_data()
            
            spy_change = data.get('SPY', {}).get('change_pct', 0)
            dxy_change = data.get('DXY', {}).get('change_pct', 0)
            gld_change = data.get('GLD', {}).get('change_pct', 0)
            
            # Simple sentiment
            if spy_change > 1 and dxy_change < 0:
                sentiment = 'BULLISH'
            elif spy_change < -1 and dxy_change > 0:
                sentiment = 'BEARISH'
            else:
                sentiment = 'NEUTRAL'
            
            return {
                'sentiment': sentiment,
                'spy_change_pct': round(spy_change, 2),
                'dxy_level': data.get('DXY', {}).get('current'),
                'gold_change_pct': round(gld_change, 2),
                'updated': datetime.now().isoformat()
            }
        except:
            return {'sentiment': 'UNKNOWN', 'error': 'Failed to fetch data'}
    
    def should_trade(self, btc_prices: list) -> Dict:
        """
        Simple decision: should we trade based on macro conditions?
        """
        analysis = self.analyze_correlations(btc_prices)
        signal = analysis.get('signal', {})
        
        return {
            'should_trade': signal.get('confidence', 0) > 0.55,
            'direction': signal.get('direction', 'NEUTRAL'),
            'regime': analysis.get('regime', 'UNKNOWN'),
            'reasons': signal.get('reasons', [])
        }
