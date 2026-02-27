import requests
import pandas as pd
import yfinance as yf
import time
from datetime import datetime, timedelta

class MacroAnalyzer:
    """
    Fetches real-world macroeconomic data to actively influence BotEngine trading decisions.
    Integrates Fear & Greed Index and traditional Stock Market correlation (DXY/SPX).
    """
    
    def __init__(self):
        self.fear_greed_url = "https://api.alternative.me/fng/?limit=1"
        self._cache = {}
        self._cache_ttl = 3600  # 1 hour cache for slow-moving macro data

    def _get_cache(self, key):
        if key in self._cache:
            data, timestamp = self._cache[key]
            if time.time() - timestamp < self._cache_ttl:
                return data
        return None
        
    def _set_cache(self, key, data):
        self._cache[key] = (data, time.time())

    def get_fear_and_greed(self):
        """
        Fetches the current Crypto Fear & Greed Index (0-100).
        0-20 = Extreme Fear (Potential Buying Opportunity / Capitulation)
        80-100 = Extreme Greed (Potential Selling Opportunity / Overheated)
        """
        import time
        cache_key = 'fng'
        cached = self._get_cache(cache_key)
        if cached:
            return cached
            
        try:
            response = requests.get(self.fear_greed_url, timeout=5)
            if response.status_code == 200:
                data = response.json()
                if 'data' in data and len(data['data']) > 0:
                    val_str = data['data'][0].get('value')
                    classification = data['data'][0].get('value_classification')
                    
                    result = {
                        'value': int(val_str),
                        'classification': classification
                    }
                    self._set_cache(cache_key, result)
                    return result
        except Exception as e:
            print(f"[MacroAnalyzer] Fear & Greed API Error: {e}")
            
        # Return neutral fallback
        return {'value': 50, 'classification': 'Neutral'}

    def get_tradfi_correlation(self):
        """
        Uses yfinance to pull the recent performance of DXY (US Dollar Index)
        and SPY (S&P 500) to gauge risk-on vs risk-off sentiment.
        """
        import time
        cache_key = 'tradfi'
        cached = self._get_cache(cache_key)
        if cached:
            return cached
            
        try:
            # DXY = Strong dollar usually means weak crypto (Risk-Off)
            # SPY = Strong stocks usually correlate with strong crypto (Risk-On)
            start_date = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
            
            dxy_data = yf.download("DX-Y.NYB", start=start_date, progress=False)
            spy_data = yf.download("SPY", start=start_date, progress=False)
            
            if len(dxy_data) >= 2 and len(spy_data) >= 2:
                # Calculate 1-day percentage change
                dxy_change = ((dxy_data['Close'].iloc[-1] - dxy_data['Close'].iloc[-2]) / dxy_data['Close'].iloc[-2]) * 100
                spy_change = ((spy_data['Close'].iloc[-1] - spy_data['Close'].iloc[-2]) / spy_data['Close'].iloc[-2]) * 100
                
                # Extract scalar values from pandas Series blocks
                dxy_val = float(dxy_change.iloc[0]) if isinstance(dxy_change, pd.Series) else float(dxy_change)
                spy_val = float(spy_change.iloc[0]) if isinstance(spy_change, pd.Series) else float(spy_change)
                
                risk_sentiment = 'NEUTRAL'
                score_modifier = 0
                
                # Risk On: Stocks Up, Dollar Down = Good for Crypto
                if spy_val > 0.5 and dxy_val < -0.2:
                    risk_sentiment = 'RISK-ON'
                    score_modifier = 10 # Boost confidence
                # Risk Off: Stocks Down, Dollar Up = Bad for Crypto 
                elif spy_val < -0.5 and dxy_val > 0.2:
                    risk_sentiment = 'RISK-OFF'
                    score_modifier = -10 # Dampen confidence
                    
                result = {
                    'dxy_daily_change_pct': round(dxy_val, 2),
                    'spy_daily_change_pct': round(spy_val, 2),
                    'risk_sentiment': risk_sentiment,
                    'score_modifier': score_modifier
                }
                self._set_cache(cache_key, result)
                return result
                
        except Exception as e:
            print(f"[MacroAnalyzer] YFinance Error: {e}")
            
        return {
            'dxy_daily_change_pct': 0,
            'spy_daily_change_pct': 0,
            'risk_sentiment': 'NEUTRAL',
            'score_modifier': 0
        }
        
    def generate_macro_score(self):
        """
        Combines Fear & Greed and TradFi correlations into a single fundamental score adjuster.
        Returns a dictionary to be merged into bot.py's evaluating function.
        """
        fng = self.get_fear_and_greed()
        tradfi = self.get_tradfi_correlation()
        
        final_adjustment = tradfi.get('score_modifier', 0)
        reasons = []
        
        # Adjust based on Fear and Greed
        fng_val = fng.get('value', 50)
        if fng_val >= 80:
            # Extreme Greed - Be careful buying
            final_adjustment -= 15
            reasons.append(f"Extreme Greed ({fng_val})")
        elif fng_val <= 20:
            # Extreme Fear - Could be a massive buying opportunity
            final_adjustment += 15
            reasons.append(f"Extreme Fear ({fng_val})")
            
        if tradfi.get('risk_sentiment') != 'NEUTRAL':
            reasons.append(f"TradFi {tradfi.get('risk_sentiment')}")
            
        return {
            'macro_score_adjustment': final_adjustment,
            'fng': fng,
            'tradfi': tradfi,
            'description': " + ".join(reasons) if reasons else "Neutral Macro"
        }
