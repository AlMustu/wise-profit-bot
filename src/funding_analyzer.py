"""
Funding Rate and Open Interest Analyzer
Uses futures market data to inform spot trading decisions.
High positive funding = overleveraged longs (bearish for spot)
High negative funding = overleveraged shorts (bullish for spot)
"""
import requests
from datetime import datetime


class FundingAnalyzer:
    """
    Analyzes funding rates and open interest from perpetual futures markets.
    Even for spot trading, this provides valuable sentiment data.
    """
    
    def __init__(self):
        self.binance_futures_url = "https://fapi.binance.com"
        self.cache = {}
        self.cache_ttl = 300  # 5 minutes
    
    def get_funding_rate(self, symbol: str) -> dict:
        """
        Get current funding rate for a symbol.
        
        Returns:
            dict: {
                'rate': float (e.g., 0.0001 = 0.01%),
                'rate_pct': float (e.g., 0.01),
                'sentiment': 'BULLISH' | 'BEARISH' | 'NEUTRAL',
                'signal': 'BUY' | 'SELL' | 'NEUTRAL'
            }
        """
        try:
            # Convert spot symbol to futures format
            futures_symbol = symbol.replace('/', '').upper()
            
            url = f"{self.binance_futures_url}/fapi/v1/fundingRate"
            params = {'symbol': futures_symbol, 'limit': 1}
            
            response = requests.get(url, params=params, timeout=5)
            data = response.json()
            
            if not data or isinstance(data, dict) and 'code' in data:
                return self._default_response()
            
            rate = float(data[0]['fundingRate'])
            rate_pct = rate * 100
            
            # Interpret funding rate
            # Positive = longs pay shorts (bullish sentiment, but risky)
            # Negative = shorts pay longs (bearish sentiment, potential squeeze)
            
            if rate > 0.0003:  # > 0.03% = very high
                sentiment = 'OVERLEVERAGED_LONGS'
                signal = 'SELL'  # Expect dump
            elif rate < -0.0003:  # < -0.03% = very negative
                sentiment = 'OVERLEVERAGED_SHORTS'
                signal = 'BUY'  # Expect squeeze
            elif rate > 0.0001:
                sentiment = 'BULLISH'
                signal = 'NEUTRAL'
            elif rate < -0.0001:
                sentiment = 'BEARISH'
                signal = 'NEUTRAL'
            else:
                sentiment = 'NEUTRAL'
                signal = 'NEUTRAL'
            
            return {
                'rate': rate,
                'rate_pct': round(rate_pct, 4),
                'sentiment': sentiment,
                'signal': signal
            }
            
        except Exception as e:
            print(f"[FUNDING] Error fetching funding rate: {e}")
            return self._default_response()
    
    def get_open_interest(self, symbol: str) -> dict:
        """
        Get open interest data for a symbol.
        Rising OI + Rising Price = Strong trend
        Rising OI + Falling Price = Shorts adding
        Falling OI = Positions closing
        """
        try:
            futures_symbol = symbol.replace('/', '').upper()
            
            url = f"{self.binance_futures_url}/fapi/v1/openInterest"
            params = {'symbol': futures_symbol}
            
            response = requests.get(url, params=params, timeout=5)
            data = response.json()
            
            if 'code' in data:
                return {'oi': 0, 'signal': 'NEUTRAL'}
            
            oi = float(data['openInterest'])
            
            return {
                'oi': oi,
                'oi_formatted': f"{oi:,.0f}",
                'signal': 'NEUTRAL'  # Need historical comparison for signal
            }
            
        except Exception as e:
            print(f"[FUNDING] Error fetching OI: {e}")
            return {'oi': 0, 'signal': 'NEUTRAL'}
    
    def get_long_short_ratio(self, symbol: str) -> dict:
        """
        Get top trader long/short ratio.
        High long ratio = crowded long = potential dump
        High short ratio = crowded short = potential squeeze
        """
        try:
            futures_symbol = symbol.replace('/', '').upper()
            
            url = f"{self.binance_futures_url}/futures/data/topLongShortAccountRatio"
            params = {'symbol': futures_symbol, 'period': '1h', 'limit': 1}
            
            response = requests.get(url, params=params, timeout=5)
            data = response.json()
            
            if not data:
                return {'ratio': 1.0, 'signal': 'NEUTRAL'}
            
            ratio = float(data[0]['longShortRatio'])
            
            # ratio > 1 = more longs, < 1 = more shorts
            if ratio > 2.0:
                signal = 'SELL'  # Too many longs
            elif ratio < 0.5:
                signal = 'BUY'  # Too many shorts
            else:
                signal = 'NEUTRAL'
            
            return {
                'ratio': round(ratio, 2),
                'signal': signal,
                'interpretation': 'LONG_HEAVY' if ratio > 1.5 else 'SHORT_HEAVY' if ratio < 0.67 else 'BALANCED'
            }
            
        except Exception as e:
            print(f"[FUNDING] Error fetching L/S ratio: {e}")
            return {'ratio': 1.0, 'signal': 'NEUTRAL'}
    
    def get_derivatives_score(self, symbol: str) -> dict:
        """
        Combined derivatives analysis score.
        
        Returns:
            dict: {
                'score': int (-3 to 3),
                'bias': 'BULLISH' | 'BEARISH' | 'NEUTRAL',
                'should_trade': bool,
                'reason': str
            }
        """
        funding = self.get_funding_rate(symbol)
        ls_ratio = self.get_long_short_ratio(symbol)
        
        score = 0
        reasons = []
        
        # Funding rate signal
        if funding['signal'] == 'BUY':
            score += 2
            reasons.append(f"Negative funding ({funding['rate_pct']:.3f}%) - Short squeeze likely")
        elif funding['signal'] == 'SELL':
            score -= 2
            reasons.append(f"High funding ({funding['rate_pct']:.3f}%) - Overleveraged longs")
        
        # Long/Short ratio
        if ls_ratio['signal'] == 'BUY':
            score += 1
            reasons.append("Shorts crowded - Potential squeeze")
        elif ls_ratio['signal'] == 'SELL':
            score -= 1
            reasons.append("Longs crowded - Potential dump")
        
        # Determine final bias
        if score >= 2:
            bias = 'BULLISH'
            should_trade = True
        elif score <= -2:
            bias = 'BEARISH'
            should_trade = False  # Don't buy in bearish derivatives sentiment
        else:
            bias = 'NEUTRAL'
            should_trade = True
        
        return {
            'score': score,
            'bias': bias,
            'should_trade': should_trade,
            'funding': funding,
            'ls_ratio': ls_ratio,
            'reason': ' | '.join(reasons) if reasons else 'Derivatives neutral'
        }
    
    def _default_response(self):
        return {
            'rate': 0,
            'rate_pct': 0,
            'sentiment': 'NEUTRAL',
            'signal': 'NEUTRAL'
        }
