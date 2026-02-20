"""
Order Flow Analysis
Analyzes order book depth and volume delta to detect buying/selling pressure.
"""
import pandas as pd
from src.exchange_manager import ExchangeManager


class OrderFlowAnalyzer:
    """
    Analyzes order book and trade flow for market microstructure signals.
    """
    
    def __init__(self, exchange: ExchangeManager):
        self.exchange = exchange
    
    def get_order_book_imbalance(self, symbol: str, depth: int = 20) -> dict:
        """
        Analyze order book for bid/ask imbalance.
        
        Returns:
            dict: {
                'imbalance': float (-1 to 1, positive = more bids),
                'bid_volume': float,
                'ask_volume': float,
                'signal': 'BUY' | 'SELL' | 'NEUTRAL'
            }
        """
        try:
            order_book = self.exchange.exchange.fetch_order_book(symbol, limit=depth)
            
            # Sum bid and ask volumes
            bids = order_book.get('bids', [])
            asks = order_book.get('asks', [])
            
            bid_volume = sum(bid[1] for bid in bids[:depth])
            ask_volume = sum(ask[1] for ask in asks[:depth])
            
            total_volume = bid_volume + ask_volume
            
            if total_volume == 0:
                return {'imbalance': 0, 'bid_volume': 0, 'ask_volume': 0, 'signal': 'NEUTRAL'}
            
            # Calculate imbalance (-1 to 1)
            imbalance = (bid_volume - ask_volume) / total_volume
            
            # Signal based on imbalance
            signal = 'NEUTRAL'
            if imbalance > 0.3:
                signal = 'BUY'  # Strong bid pressure
            elif imbalance < -0.3:
                signal = 'SELL'  # Strong ask pressure
            
            return {
                'imbalance': round(imbalance, 3),
                'bid_volume': round(bid_volume, 2),
                'ask_volume': round(ask_volume, 2),
                'signal': signal
            }
            
        except Exception as e:
            print(f"[ORDER FLOW] Error fetching order book: {e}")
            return {'imbalance': 0, 'signal': 'NEUTRAL'}
    
    def get_volume_delta(self, df: pd.DataFrame, lookback: int = 10) -> dict:
        """
        Calculate volume delta (buy volume - sell volume estimate).
        Uses candle structure to estimate direction of volume.
        
        Green candle (close > open) = buy volume
        Red candle (close < open) = sell volume
        
        Returns:
            dict: {
                'delta': float,
                'cumulative_delta': float,
                'signal': 'BUY' | 'SELL' | 'NEUTRAL'
            }
        """
        if df.empty or len(df) < lookback:
            return {'delta': 0, 'cumulative_delta': 0, 'signal': 'NEUTRAL'}
        
        recent = df.tail(lookback).copy()
        
        # Classify each candle as buy or sell volume
        recent['is_buy'] = recent['close'] > recent['open']
        recent['delta'] = recent.apply(
            lambda x: x['volume'] if x['is_buy'] else -x['volume'], 
            axis=1
        )
        
        # Current delta and cumulative
        current_delta = recent['delta'].iloc[-1]
        cumulative_delta = recent['delta'].sum()
        
        # Signal
        signal = 'NEUTRAL'
        if cumulative_delta > 0 and current_delta > 0:
            signal = 'BUY'
        elif cumulative_delta < 0 and current_delta < 0:
            signal = 'SELL'
        
        return {
            'delta': round(current_delta, 2),
            'cumulative_delta': round(cumulative_delta, 2),
            'signal': signal
        }
    
    def detect_absorption(self, symbol: str, df: pd.DataFrame) -> dict:
        """
        Detect absorption patterns where large orders absorb selling pressure.
        This is a sign of institutional accumulation.
        
        Pattern: High volume + price not moving down = buyers absorbing sellers
        """
        if len(df) < 5:
            return {'absorption': False, 'type': None}
        
        current = df.iloc[-1]
        prev = df.iloc[-2]
        
        # Get order book
        ob = self.get_order_book_imbalance(symbol)
        
        # Absorption criteria:
        # 1. High volume (> 1.5x average)
        avg_vol = df['volume'].tail(20).mean()
        high_volume = current['volume'] > avg_vol * 1.5
        
        # 2. Price stable or up despite high volume
        price_stable = abs(current['close'] - prev['close']) / prev['close'] < 0.005
        price_up = current['close'] > prev['close']
        
        # 3. Order book shows buyers
        buyers_present = ob['imbalance'] > 0.2
        
        if high_volume and (price_stable or price_up) and buyers_present:
            return {
                'absorption': True,
                'type': 'BUY',
                'confidence': 'HIGH' if ob['imbalance'] > 0.4 else 'MEDIUM'
            }
        
        return {'absorption': False, 'type': None}
    
    def get_flow_score(self, symbol: str, df: pd.DataFrame) -> dict:
        """
        Combined order flow score for signal enhancement.
        
        Returns:
            dict: {
                'score': float (-3 to 3),
                'components': dict,
                'bias': 'BULLISH' | 'BEARISH' | 'NEUTRAL'
            }
        """
        score = 0
        components = {}
        
        # 1. Order book imbalance
        ob = self.get_order_book_imbalance(symbol)
        components['order_book'] = ob['signal']
        if ob['signal'] == 'BUY':
            score += 1
        elif ob['signal'] == 'SELL':
            score -= 1
        
        # 2. Volume delta
        vd = self.get_volume_delta(df)
        components['volume_delta'] = vd['signal']
        if vd['signal'] == 'BUY':
            score += 1
        elif vd['signal'] == 'SELL':
            score -= 1
        
        # 3. Absorption
        absorb = self.detect_absorption(symbol, df)
        components['absorption'] = absorb['absorption']
        if absorb['absorption'] and absorb['type'] == 'BUY':
            score += 1
        
        # Determine bias
        if score >= 2:
            bias = 'BULLISH'
        elif score <= -2:
            bias = 'BEARISH'
        else:
            bias = 'NEUTRAL'
        
        return {
            'score': score,
            'components': components,
            'bias': bias
        }
