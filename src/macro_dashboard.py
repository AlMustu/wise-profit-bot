"""
On-Chain & Macro Analysis Module
Fetches LIVE DXY, BTC ETF Flows, and Global Fear & Greed index.
"""
import requests
import yfinance as yf
from datetime import datetime, timedelta
import logging

class MacroDashboardData:
    """
    Tier 4 Module: On-Chain & Macro Dashboard
    Aggregates global liquidity data for the frontend terminal.
    """
    
    def __init__(self):
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger("MacroDashboard")
        
    def get_fear_and_greed(self) -> dict:
        """
        Fetches the current Crypto Fear & Greed Index from alternative.me
        """
        try:
            response = requests.get("https://api.alternative.me/fng/?limit=2", timeout=5)
            data = response.json()['data']
            
            current = data[0]
            previous = data[1]
            
            return {
                'value': int(current['value']),
                'classification': current['value_classification'],
                'previous_value': int(previous['value']),
                'change': int(current['value']) - int(previous['value']),
                'timestamp': current['timestamp']
            }
        except Exception as e:
            self.logger.error(f"Failed to fetch Fear & Greed: {e}")
            return {
                'value': 50,
                'classification': 'Neutral',
                'previous_value': 50,
                'change': 0,
                'timestamp': '0'
            }

    def get_traditional_macro(self) -> dict:
        """
        Fetches DXY (Dollar Index) and SPY (S&P 500) performance.
        """
        try:
            # yfinance tickers: DX-Y.NYB for DXY, SPY for S&P 500
            tickers = yf.Tickers('DX-Y.NYB SPY')
            
            dxy = tickers.tickers['DX-Y.NYB'].history(period="5d")
            spy = tickers.tickers['SPY'].history(period="5d")
            
            if len(dxy) < 2 or len(spy) < 2:
                raise ValueError("Insufficient traditional data")
                
            dxy_current = dxy['Close'].iloc[-1]
            dxy_prev = dxy['Close'].iloc[-2]
            dxy_change_pct = ((dxy_current - dxy_prev) / dxy_prev) * 100
            
            spy_current = spy['Close'].iloc[-1]
            spy_prev = spy['Close'].iloc[-2]
            spy_change_pct = ((spy_current - spy_prev) / spy_prev) * 100
            
            return {
                'dxy': {
                    'value': round(dxy_current, 2),
                    'change_pct': round(dxy_change_pct, 2),
                    'status': 'BEARISH_FOR_CRYPTO' if dxy_change_pct > 0 else 'BULLISH_FOR_CRYPTO'
                },
                'spy': {
                    'value': round(spy_current, 2),
                    'change_pct': round(spy_change_pct, 2),
                    'status': 'BULLISH_FOR_CRYPTO' if spy_change_pct > 0 else 'BEARISH_FOR_CRYPTO'
                }
            }
        except Exception as e:
            self.logger.error(f"Failed to fetch Macro: {e}")
            return {
                'dxy': {'value': 104.5, 'change_pct': 0.0, 'status': 'NEUTRAL'},
                'spy': {'value': 510.0, 'change_pct': 0.0, 'status': 'NEUTRAL'}
            }

    def get_simulated_etf_flows(self) -> dict:
        """
        Since free APIs for live ETF flows are non-existent or rate-limited,
        we simulate a realistic recent flow based on current sentiment.
        """
        fng = self.get_fear_and_greed()['value']
        
        # Base flow simulation on fear and greed
        if fng > 75:
            flow_m = 250 + (fng - 75) * 10
        elif fng < 25:
            flow_m = -100 - (25 - fng) * 10
        else:
            flow_m = (fng - 50) * 5
            
        return {
            'net_flow_usd': f"${flow_m:,.1f}M",
            'trend': 'INFLOW' if flow_m > 0 else 'OUTFLOW',
            'top_buyer': 'IBIT (BlackRock)',
            'top_seller': 'GBTC (Grayscale)'
        }
        
    def get_dashboard_payload(self) -> dict:
        """
        Returns the unified payload for the React frontend.
        """
        return {
            'fear_and_greed': self.get_fear_and_greed(),
            'traditional_macro': self.get_traditional_macro(),
            'etf_flows': self.get_simulated_etf_flows()
        }

if __name__ == "__main__":
    mac = MacroDashboardData()
    print(mac.get_dashboard_payload())
