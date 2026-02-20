"""
Liquidation Heatmap Integration
Monitors liquidation levels to avoid buying near large liquidation clusters.
"""
import requests
from datetime import datetime


class LiquidationAnalyzer:
    """
    Analyzes liquidation data to identify risk zones and potential squeeze areas.
    """
    
    def __init__(self):
        # Coinglass API (free tier has limits)
        self.coinglass_url = "https://open-api.coinglass.com/public/v2"
        
        # Alternative: use Binance liquidation stream
        self.binance_liq_url = "https://fapi.binance.com/fapi/v1/allForceOrders"
        
        self.cache = {}
        self.cache_ttl = 60  # 1 minute
    
    def get_recent_liquidations(self, symbol: str, limit: int = 100) -> list:
        """
        Get recent liquidation orders from Binance Futures.
        """
        try:
            futures_symbol = symbol.replace('/', '').upper()
            
            params = {'symbol': futures_symbol, 'limit': limit}
            response = requests.get(self.binance_liq_url, params=params, timeout=5)
            data = response.json()
            
            if isinstance(data, dict) and 'code' in data:
                return []
            
            liquidations = []
            for liq in data:
                liquidations.append({
                    'price': float(liq['price']),
                    'qty': float(liq['origQty']),
                    'side': liq['side'],  # BUY = short liq, SELL = long liq
                    'time': datetime.fromtimestamp(liq['time'] / 1000).isoformat(),
                    'usd_value': float(liq['price']) * float(liq['origQty'])
                })
            
            return liquidations
            
        except Exception as e:
            print(f"[LIQUIDATION] Error: {e}")
            return []
    
    def analyze_liquidation_clusters(self, symbol: str, current_price: float) -> dict:
        """
        Identify liquidation clusters above and below current price.
        
        Returns:
            dict: {
                'longs_at_risk': float (USD value of long liqs below price),
                'shorts_at_risk': float (USD value of short liqs above price),
                'nearest_long_cluster': float (price),
                'nearest_short_cluster': float (price),
                'signal': 'BUY' | 'SELL' | 'NEUTRAL'
            }
        """
        liquidations = self.get_recent_liquidations(symbol)
        
        if not liquidations:
            return {'signal': 'NEUTRAL', 'reason': 'No liquidation data'}
        
        # Separate by side
        # SELL orders = long liquidations (price dropped)
        # BUY orders = short liquidations (price spiked)
        long_liqs = [l for l in liquidations if l['side'] == 'SELL']
        short_liqs = [l for l in liquidations if l['side'] == 'BUY']
        
        # Calculate clusters
        longs_below = sum(l['usd_value'] for l in long_liqs if l['price'] < current_price)
        shorts_above = sum(l['usd_value'] for l in short_liqs if l['price'] > current_price)
        
        # Find nearest cluster prices
        long_prices = [l['price'] for l in long_liqs if l['price'] < current_price]
        short_prices = [l['price'] for l in short_liqs if l['price'] > current_price]
        
        nearest_long = max(long_prices) if long_prices else 0
        nearest_short = min(short_prices) if short_prices else 0
        
        # Signal logic
        # If more shorts above = potential short squeeze = bullish
        # If more longs below = potential cascade = bearish
        signal = 'NEUTRAL'
        reason = ""
        
        if shorts_above > longs_below * 1.5:
            signal = 'BUY'
            reason = f"Short squeeze potential (${shorts_above:,.0f} shorts above)"
        elif longs_below > shorts_above * 1.5:
            signal = 'SELL'
            reason = f"Long cascade risk (${longs_below:,.0f} longs below)"
        
        return {
            'longs_at_risk': round(longs_below, 2),
            'shorts_at_risk': round(shorts_above, 2),
            'nearest_long_cluster': nearest_long,
            'nearest_short_cluster': nearest_short,
            'signal': signal,
            'reason': reason
        }
    
    def get_liquidation_levels(self, symbol: str, current_price: float) -> dict:
        """
        Estimate key liquidation levels based on common leverage.
        
        Common leverage levels: 5x, 10x, 25x, 50x, 100x
        """
        levels = {}
        
        # Long liquidation prices (below current)
        for leverage in [5, 10, 25, 50, 100]:
            # Approximate: liq price = entry * (1 - 1/leverage + buffer)
            buffer = 0.005  # 0.5% maintenance margin
            liq_pct = (1 / leverage) - buffer
            levels[f'long_{leverage}x'] = round(current_price * (1 - liq_pct), 4)
        
        # Short liquidation prices (above current)
        for leverage in [5, 10, 25, 50, 100]:
            liq_pct = (1 / leverage) - 0.005
            levels[f'short_{leverage}x'] = round(current_price * (1 + liq_pct), 4)
        
        return {
            'current_price': current_price,
            'levels': levels,
            'danger_zone_long': levels['long_10x'],  # 10x longs get liquidated here
            'danger_zone_short': levels['short_10x']
        }
    
    def should_avoid_entry(self, symbol: str, current_price: float, side: str) -> dict:
        """
        Check if we should avoid entry due to liquidation risk.
        
        Args:
            symbol: Trading pair
            current_price: Current price
            side: 'BUY' or 'SELL'
        """
        analysis = self.analyze_liquidation_clusters(symbol, current_price)
        levels = self.get_liquidation_levels(symbol, current_price)
        
        avoid = False
        reasons = []
        
        if side == 'BUY':
            # Avoid buying if large long liquidation cluster nearby
            if analysis['longs_at_risk'] > 1000000:  # $1M+ at risk
                pct_to_cluster = (current_price - analysis['nearest_long_cluster']) / current_price * 100
                if pct_to_cluster < 3:  # Within 3% of cluster
                    avoid = True
                    reasons.append(f"Long cascade risk: ${analysis['longs_at_risk']:,.0f} within {pct_to_cluster:.1f}%")
        
        return {
            'avoid': avoid,
            'reasons': reasons,
            'analysis': analysis,
            'levels': levels
        }
    
    def get_heatmap_summary(self, symbol: str) -> dict:
        """
        Get a summary of liquidation heatmap for display.
        """
        try:
            ticker = requests.get(
                f"https://fapi.binance.com/fapi/v1/ticker/price?symbol={symbol.replace('/', '')}"
            ).json()
            current_price = float(ticker['price'])
        except:
            return {'error': 'Could not fetch price'}
        
        analysis = self.analyze_liquidation_clusters(symbol, current_price)
        levels = self.get_liquidation_levels(symbol, current_price)
        
        return {
            'symbol': symbol,
            'current_price': current_price,
            'longs_at_risk_usd': analysis['longs_at_risk'],
            'shorts_at_risk_usd': analysis['shorts_at_risk'],
            'bias': analysis['signal'],
            'key_levels': {
                '10x_long_liq': levels['levels']['long_10x'],
                '10x_short_liq': levels['levels']['short_10x'],
                '25x_long_liq': levels['levels']['long_25x'],
                '25x_short_liq': levels['levels']['short_25x']
            }
        }
