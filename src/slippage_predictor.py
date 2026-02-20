"""
Slippage Predictor
Predicts and minimizes slippage before placing orders.
"""
import numpy as np
from datetime import datetime


class SlippagePredictor:
    """
    Predicts slippage and optimizes order execution.
    Features:
    - Predict slippage before orders
    - Smart order splitting
    - Optimal execution timing
    """
    
    def __init__(self, exchange=None):
        self.exchange = exchange
        
        # Slippage history for learning
        self.slippage_history = {}
        
        # Thresholds
        self.max_acceptable_slippage = 0.005  # 0.5%
    
    def predict_slippage(self, symbol: str, side: str, amount: float) -> dict:
        """
        Predict slippage for a given order.
        """
        try:
            # Get order book
            ob = self.exchange.exchange.fetch_order_book(symbol, limit=50)
            
            if side.upper() == 'BUY':
                orders = ob['asks']
            else:
                orders = ob['bids']
            
            if not orders:
                return {'predicted_slippage': 0, 'error': 'No orders'}
            
            best_price = orders[0][0]
            
            # Simulate filling the order
            remaining = amount
            total_cost = 0
            
            for price, qty in orders:
                fill_qty = min(remaining, qty)
                total_cost += fill_qty * price
                remaining -= fill_qty
                
                if remaining <= 0:
                    break
            
            if remaining > 0:
                # Not enough liquidity
                return {
                    'predicted_slippage': 0.05,  # 5% penalty
                    'warning': 'Insufficient liquidity',
                    'fillable_pct': round((amount - remaining) / amount * 100, 1)
                }
            
            avg_fill_price = total_cost / amount
            slippage = abs(avg_fill_price - best_price) / best_price
            
            return {
                'predicted_slippage': round(slippage * 100, 3),
                'best_price': best_price,
                'avg_fill_price': round(avg_fill_price, 6),
                'acceptable': slippage <= self.max_acceptable_slippage
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def get_optimal_split(self, symbol: str, side: str, total_amount: float) -> dict:
        """
        Calculate optimal order splitting to minimize slippage.
        """
        # Check slippage for full order
        full_slip = self.predict_slippage(symbol, side, total_amount)
        
        if full_slip.get('acceptable'):
            return {
                'splits': 1,
                'amounts': [total_amount],
                'expected_slippage': full_slip['predicted_slippage']
            }
        
        # Try different split counts
        best_splits = None
        best_slippage = float('inf')
        
        for n_splits in [2, 3, 5, 10]:
            split_amount = total_amount / n_splits
            
            # Estimate total slippage (linear approximation)
            split_slip = self.predict_slippage(symbol, side, split_amount)
            
            if 'error' not in split_slip:
                total_slippage = split_slip['predicted_slippage']
                
                if total_slippage < best_slippage:
                    best_slippage = total_slippage
                    best_splits = n_splits
        
        if best_splits:
            return {
                'splits': best_splits,
                'amounts': [total_amount / best_splits] * best_splits,
                'expected_slippage': round(best_slippage, 3),
                'delay_between_ms': 500
            }
        
        return {
            'splits': 1,
            'amounts': [total_amount],
            'warning': 'Could not optimize'
        }
    
    def get_liquidity_score(self, symbol: str) -> dict:
        """
        Get liquidity score for a symbol.
        """
        try:
            ob = self.exchange.exchange.fetch_order_book(symbol, limit=20)
            
            bid_vol = sum(o[1] for o in ob['bids'][:10])
            ask_vol = sum(o[1] for o in ob['asks'][:10])
            
            # Check spread
            best_bid = ob['bids'][0][0] if ob['bids'] else 0
            best_ask = ob['asks'][0][0] if ob['asks'] else 0
            spread = (best_ask - best_bid) / best_bid if best_bid > 0 else 0
            
            # Score (0-100)
            vol_score = min((bid_vol + ask_vol) * 10, 50)
            spread_score = max(50 - spread * 1000, 0)
            
            total_score = vol_score + spread_score
            
            return {
                'score': round(total_score),
                'bid_volume': round(bid_vol, 4),
                'ask_volume': round(ask_vol, 4),
                'spread_pct': round(spread * 100, 3),
                'grade': 'A' if total_score >= 80 else 'B' if total_score >= 60 else 'C' if total_score >= 40 else 'D'
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def get_best_execution_time(self, symbol: str) -> dict:
        """
        Suggest best time for execution based on historical patterns.
        """
        # Heuristics based on typical market patterns
        now = datetime.now()
        hour = now.hour
        weekday = now.weekday()
        
        # Low volume hours (higher slippage risk)
        low_volume_hours = [2, 3, 4, 5]  # UTC
        
        # High volume hours (better execution)
        high_volume_hours = [14, 15, 16, 17]  # US market hours
        
        if hour in low_volume_hours:
            return {
                'current_quality': 'POOR',
                'recommendation': 'Wait for higher volume',
                'best_hours': high_volume_hours
            }
        elif hour in high_volume_hours:
            return {
                'current_quality': 'GOOD',
                'recommendation': 'Execute now'
            }
        else:
            return {
                'current_quality': 'MODERATE',
                'recommendation': 'Acceptable execution'
            }
    
    def record_actual_slippage(self, symbol: str, expected_price: float, 
                                actual_price: float, amount: float):
        """
        Record actual slippage for learning.
        """
        slippage = abs(actual_price - expected_price) / expected_price
        
        if symbol not in self.slippage_history:
            self.slippage_history[symbol] = []
        
        self.slippage_history[symbol].append({
            'slippage': slippage,
            'amount': amount,
            'time': datetime.now().isoformat()
        })
    
    def get_historical_slippage(self, symbol: str) -> dict:
        """
        Get historical slippage statistics.
        """
        history = self.slippage_history.get(symbol, [])
        
        if not history:
            return {'avg_slippage': 0, 'records': 0}
        
        slippages = [h['slippage'] for h in history]
        
        return {
            'avg_slippage': round(np.mean(slippages) * 100, 3),
            'max_slippage': round(max(slippages) * 100, 3),
            'min_slippage': round(min(slippages) * 100, 3),
            'records': len(history)
        }
    
    def should_execute(self, symbol: str, side: str, amount: float) -> dict:
        """
        Overall check if trade should be executed now.
        """
        slippage = self.predict_slippage(symbol, side, amount)
        liquidity = self.get_liquidity_score(symbol)
        timing = self.get_best_execution_time(symbol)
        
        if slippage.get('error') or liquidity.get('error'):
            return {'execute': True, 'reason': 'No data, proceed with caution'}
        
        if not slippage.get('acceptable'):
            split = self.get_optimal_split(symbol, side, amount)
            return {
                'execute': False,
                'reason': f"High slippage: {slippage['predicted_slippage']}%",
                'recommendation': f"Split into {split['splits']} orders"
            }
        
        if liquidity['grade'] in ['D']:
            return {
                'execute': False,
                'reason': 'Poor liquidity',
                'recommendation': 'Wait or reduce size'
            }
        
        return {
            'execute': True,
            'slippage': slippage['predicted_slippage'],
            'liquidity_grade': liquidity['grade']
        }
