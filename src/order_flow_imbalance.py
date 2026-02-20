"""
Order Flow Imbalance Trading
Detect institutional order flow for alpha.
"""
from datetime import datetime
from typing import List
import numpy as np


class OrderFlowImbalance:
    """
    Order flow imbalance detection and trading.
    Features:
    - Buy/sell imbalance detection
    - Large order identification
    - Institutional flow signals
    """
    
    def __init__(self, exchange=None):
        self.exchange = exchange
        
        # Detection thresholds
        self.imbalance_threshold = 0.6  # 60% one-sided = imbalance
        self.large_order_mult = 3       # 3x average = large order
        self.lookback_trades = 100
        
        # Cache
        self.flow_cache = {}
        
        # Signals history
        self.signals: List[dict] = []
    
    def analyze_order_flow(self, symbol: str) -> dict:
        """
        Analyze recent order flow for imbalances.
        """
        try:
            trades = self.exchange.exchange.fetch_trades(symbol, limit=self.lookback_trades)
            
            if len(trades) < 20:
                return {'error': 'Insufficient trades'}
            
            # Separate buys and sells
            buys = [t for t in trades if t['side'] == 'buy']
            sells = [t for t in trades if t['side'] == 'sell']
            
            buy_volume = sum(t['amount'] for t in buys)
            sell_volume = sum(t['amount'] for t in sells)
            total_volume = buy_volume + sell_volume
            
            if total_volume == 0:
                return {'imbalance': 0}
            
            # Calculate imbalance
            buy_pct = buy_volume / total_volume
            sell_pct = sell_volume / total_volume
            
            imbalance = buy_pct - sell_pct  # Positive = buy pressure
            
            # Detect large orders
            amounts = [t['amount'] for t in trades]
            avg_amount = np.mean(amounts)
            large_buys = sum(1 for t in buys if t['amount'] > avg_amount * self.large_order_mult)
            large_sells = sum(1 for t in sells if t['amount'] > avg_amount * self.large_order_mult)
            
            # Determine signal
            signal = self._get_signal(imbalance, large_buys, large_sells)
            
            result = {
                'symbol': symbol,
                'buy_volume': round(buy_volume, 4),
                'sell_volume': round(sell_volume, 4),
                'buy_pct': round(buy_pct * 100, 1),
                'sell_pct': round(sell_pct * 100, 1),
                'imbalance': round(imbalance, 3),
                'large_buys': large_buys,
                'large_sells': large_sells,
                'signal': signal,
                'timestamp': datetime.now().isoformat()
            }
            
            self.flow_cache[symbol] = result
            
            if signal['action'] != 'NEUTRAL':
                self.signals.append(result)
            
            return result
            
        except Exception as e:
            return {'error': str(e)}
    
    def _get_signal(self, imbalance: float, large_buys: int, large_sells: int) -> dict:
        """
        Generate trading signal from imbalance.
        """
        # Strong buy pressure
        if imbalance > self.imbalance_threshold:
            if large_buys > large_sells:
                return {
                    'action': 'STRONG_BUY',
                    'reason': 'Heavy institutional buying',
                    'confidence': min(imbalance + 0.2, 1.0)
                }
            return {
                'action': 'BUY',
                'reason': 'Buy pressure detected',
                'confidence': imbalance
            }
        
        # Strong sell pressure
        elif imbalance < -self.imbalance_threshold:
            if large_sells > large_buys:
                return {
                    'action': 'STRONG_SELL',
                    'reason': 'Heavy institutional selling',
                    'confidence': min(abs(imbalance) + 0.2, 1.0)
                }
            return {
                'action': 'SELL',
                'reason': 'Sell pressure detected',
                'confidence': abs(imbalance)
            }
        
        # Moderate imbalance
        elif abs(imbalance) > 0.3:
            action = 'LEAN_BUY' if imbalance > 0 else 'LEAN_SELL'
            return {
                'action': action,
                'reason': 'Moderate order flow bias',
                'confidence': abs(imbalance)
            }
        
        return {
            'action': 'NEUTRAL',
            'reason': 'Balanced order flow',
            'confidence': 0
        }
    
    def detect_large_orders(self, symbol: str) -> List[dict]:
        """
        Detect unusually large orders.
        """
        try:
            trades = self.exchange.exchange.fetch_trades(symbol, limit=200)
            
            if len(trades) < 50:
                return []
            
            amounts = [t['amount'] for t in trades]
            avg_amount = np.mean(amounts)
            std_amount = np.std(amounts)
            
            threshold = avg_amount + (std_amount * 2)
            
            large = []
            for trade in trades:
                if trade['amount'] > threshold:
                    large.append({
                        'side': trade['side'],
                        'amount': trade['amount'],
                        'price': trade['price'],
                        'size_vs_avg': round(trade['amount'] / avg_amount, 1),
                        'time': datetime.fromtimestamp(trade['timestamp']/1000).isoformat()
                    })
            
            return sorted(large, key=lambda x: x['amount'], reverse=True)[:10]
            
        except Exception as e:
            return [{'error': str(e)}]
    
    def get_volume_delta(self, symbol: str) -> dict:
        """
        Calculate cumulative volume delta.
        """
        try:
            trades = self.exchange.exchange.fetch_trades(symbol, limit=500)
            
            # CVD = cumulative (buy volume - sell volume)
            delta = 0
            deltas = []
            
            for trade in sorted(trades, key=lambda x: x['timestamp']):
                if trade['side'] == 'buy':
                    delta += trade['amount']
                else:
                    delta -= trade['amount']
                deltas.append(delta)
            
            # Trend in delta
            if len(deltas) > 10:
                recent = deltas[-10:]
                trend = recent[-1] - recent[0]
            else:
                trend = 0
            
            return {
                'symbol': symbol,
                'current_delta': round(delta, 4),
                'delta_trend': 'BULLISH' if trend > 0 else 'BEARISH' if trend < 0 else 'NEUTRAL',
                'trend_magnitude': round(abs(trend), 4)
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def get_absorption_signals(self, symbol: str) -> dict:
        """
        Detect price absorption (large orders not moving price).
        """
        try:
            trades = self.exchange.exchange.fetch_trades(symbol, limit=100)
            
            if len(trades) < 20:
                return {'absorption': False}
            
            # Check if large volume with small price change
            volumes = [t['amount'] for t in trades]
            prices = [t['price'] for t in trades]
            
            total_volume = sum(volumes)
            price_change = abs(prices[-1] - prices[0]) / prices[0]
            
            avg_volume = np.mean(volumes)
            
            # High volume + low price change = absorption
            is_absorption = total_volume > avg_volume * 50 and price_change < 0.001
            
            if is_absorption:
                # Determine who is absorbing
                buys = sum(t['amount'] for t in trades if t['side'] == 'buy')
                sells = sum(t['amount'] for t in trades if t['side'] == 'sell')
                
                absorber = 'BUYERS' if buys > sells else 'SELLERS'
                
                return {
                    'absorption': True,
                    'absorber': absorber,
                    'signal': 'BULLISH' if absorber == 'BUYERS' else 'BEARISH',
                    'volume': total_volume,
                    'price_change': round(price_change * 100, 3)
                }
            
            return {
                'absorption': False,
                'price_change': round(price_change * 100, 3)
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def should_trade(self, symbol: str) -> dict:
        """
        Check if order flow supports trading.
        """
        flow = self.analyze_order_flow(symbol)
        
        if 'error' in flow:
            return {'trade': True, 'reason': 'Could not analyze flow'}
        
        signal = flow['signal']
        
        if signal['action'] in ['STRONG_BUY', 'STRONG_SELL']:
            return {
                'trade': True,
                'direction': 'BUY' if 'BUY' in signal['action'] else 'SELL',
                'confidence': signal['confidence'],
                'reason': signal['reason']
            }
        
        return {
            'trade': False,
            'reason': 'No strong order flow signal',
            'imbalance': flow['imbalance']
        }
    
    def get_recent_signals(self, limit: int = 20) -> List[dict]:
        """
        Get recent order flow signals.
        """
        return self.signals[-limit:]
