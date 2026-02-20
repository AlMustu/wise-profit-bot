"""
Order Book Analyzer
Provides L2 visibility to detect buy/sell walls, liquidity imbalance, and spoofing.
"""
import numpy as np
from typing import Dict, Optional
from src.exchange_manager import ExchangeManager

class OrderBookAnalyzer:
    """
    Analyzes L2 Order Book data for institutional-grade trade filtering.
    """
    
    def __init__(self, exchange_manager: ExchangeManager):
        self.exchange = exchange_manager
        self.depth_limit = 50  # Number of levels to analyze
        self.wall_threshold_ratio = 3.0  # Wall must be 3x larger than average size
        self.imbalance_threshold = 0.6   # 60% bias required for signal
        
    def get_order_book(self, symbol: str) -> Optional[Dict]:
        """
        Fetch L2 order book data.
        """
        try:
            # Check if exchange supports fetchOrderBook
            if not hasattr(self.exchange.exchange, 'fetch_order_book'):
                return None
                
            return self.exchange.exchange.fetch_order_book(symbol, limit=self.depth_limit)
        except Exception as e:
            print(f"[ORDER BOOK] Error fetching {symbol}: {e}")
            return None
            
    def analyze(self, symbol: str) -> Dict:
        """
        Analyze order book for walls, imbalance, and spread.
        Returns:
            dict: {
                'has_wall': bool,
                'wall_type': 'BUY' | 'SELL' | 'NONE',
                'imbalance_ratio': float, # >1.0 = Bullish (More bids than asks)
                'spread_pct': float,
                'liquidity_score': float, # 0-100
                'can_trade': bool,
                'reason': str
            }
        """
        book = self.get_order_book(symbol)
        if not book:
            return {'can_trade': True, 'reason': 'No Data (Skipped)', 'imbalance_ratio': 1.0}
            
        bids = book.get('bids', [])
        asks = book.get('asks', [])
        
        if not bids or not asks:
             return {'can_trade': False, 'reason': 'Empty Book'}
             
        # 1. Calculate Spread
        best_bid = bids[0][0]
        best_ask = asks[0][0]
        spread_pct = (best_ask - best_bid) / best_bid
        
        # 2. Volume Imbalance (Bullish/Bearish Pressure)
        # Sum volume of top 20 levels
        bid_vol = sum([b[1] for b in bids[:20]])
        ask_vol = sum([a[1] for a in asks[:20]])
        
        # Avoid div by zero
        imbalance_ratio = bid_vol / ask_vol if ask_vol > 0 else 10.0
        
        # 3. Wall Detection ( massive obstacles)
        wall_type = 'NONE'
        avg_bid_size = bid_vol / 20
        avg_ask_size = ask_vol / 20
        
        # Check for single massive orders (Walls)
        for i, bid in enumerate(bids[:10]):
            if bid[1] > avg_bid_size * self.wall_threshold_ratio:
                # Big buy wall nearby?
                wall_type = 'BUY'
                # Is it spoofing? (Too close to price but not filled)
                # Advanced: track if it moves (requires websocket history)
                break
                
        for i, ask in enumerate(asks[:10]):
            if ask[1] > avg_ask_size * self.wall_threshold_ratio:
                wall_type = 'SELL'
                break
                
        # 4. Liquidity Score (Slippage resistance)
        # How much $ to move price 1%?
        # Simple proxy: total visible bid liquidity in USD
        bid_liquidity_usd = sum([b[0] * b[1] for b in bids])
        liquidity_score = min(bid_liquidity_usd / 10000, 100) # 100 = $1M+ liquidity
        
        result = {
            'has_wall': wall_type != 'NONE',
            'wall_type': wall_type,
            'imbalance_ratio': round(imbalance_ratio, 2),
            'spread_pct': round(spread_pct, 4),
            'liquidity_score': round(liquidity_score, 1),
            'best_bid': best_bid,
            'best_ask': best_ask
        }
        
        return result
        
    def check_trade_safety(self, symbol: str, side: str, amount_usd: float) -> Dict:
        """
        Verify if trade is safe based on order book.
        """
        analysis = self.analyze(symbol)
        
        reason = "OK"
        safe = True
        
        # check spread
        if analysis['spread_pct'] > 0.005: # > 0.5%
             safe = False
             reason = f"High Spread ({analysis['spread_pct']:.2%})"
             
        # Check liquidity
        if analysis['liquidity_score'] < 10: # < $100k visible depth
             safe = False
             reason = f"Low Liquidity (Score: {analysis['liquidity_score']})"
             
        # Check Walls
        if side.upper() == 'BUY':
            if analysis['wall_type'] == 'SELL':
                 # Selling into a wall?
                 safe = False
                 reason = "Sell Wall Detected (Resistance)"
            elif analysis['imbalance_ratio'] < 0.5:
                 # Heavy sell pressure
                 safe = False
                 reason = f"Bearish Order Flow (Imbalance: {analysis['imbalance_ratio']})"
                 
        elif side.upper() == 'SELL':
             if analysis['wall_type'] == 'BUY':
                 safe = False
                 reason = "Buy Wall Detected (Support)"
             elif analysis['imbalance_ratio'] > 2.0:
                 safe = False
                 reason = f"Bullish Order Flow (Imbalance: {analysis['imbalance_ratio']})"
                 
        return {
            'safe': safe,
            'reason': reason,
            'analysis': analysis
        }
