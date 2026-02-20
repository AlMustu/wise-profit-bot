"""
Game Theory Optimizer
Nash Equilibrium analysis for optimal order placement.
"""
import numpy as np
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass


@dataclass
class OrderBookLevel:
    price: float
    quantity: float
    side: str  # 'bid' or 'ask'


class GameTheoryOptimizer:
    """
    Applies game theory concepts to trading decisions.
    Features:
    - Nash Equilibrium order book analysis
    - Optimal execution game
    - Market maker vs taker dynamics
    - Strategic order placement
    """
    
    def __init__(self):
        # Game parameters
        self.player_types = ['market_maker', 'taker', 'whale', 'retail']
        
        # Strategy payoff matrix (simplified)
        # Rows: Our strategy, Cols: Market condition
        self.payoff_matrix = {
            'aggressive_buy': {'trending_up': 1.0, 'ranging': 0.2, 'trending_down': -0.8},
            'passive_buy': {'trending_up': 0.6, 'ranging': 0.4, 'trending_down': -0.3},
            'aggressive_sell': {'trending_up': -0.8, 'ranging': 0.2, 'trending_down': 1.0},
            'passive_sell': {'trending_up': -0.3, 'ranging': 0.4, 'trending_down': 0.6},
            'wait': {'trending_up': 0.0, 'ranging': 0.1, 'trending_down': 0.0},
        }
    
    def analyze_order_book(self, bids: List[Tuple[float, float]], 
                           asks: List[Tuple[float, float]]) -> Dict:
        """
        Analyze order book for strategic insights using game theory.
        """
        if not bids or not asks:
            return {'error': 'Insufficient order book data'}
        
        # Calculate imbalance
        bid_volume = sum(q for p, q in bids[:10])
        ask_volume = sum(q for p, q in asks[:10])
        total_volume = bid_volume + ask_volume
        
        imbalance = (bid_volume - ask_volume) / total_volume if total_volume > 0 else 0
        
        # Identify dominant player type
        avg_bid_size = bid_volume / len(bids[:10]) if bids else 0
        avg_ask_size = ask_volume / len(asks[:10]) if asks else 0
        
        if avg_bid_size > avg_ask_size * 2:
            dominant_side = 'BUYERS'
            whale_detected = avg_bid_size > 10000  # Large orders
        elif avg_ask_size > avg_bid_size * 2:
            dominant_side = 'SELLERS'
            whale_detected = avg_ask_size > 10000
        else:
            dominant_side = 'BALANCED'
            whale_detected = False
        
        # Nash equilibrium approximation
        # In a simple game, if everyone knows the order book, the equilibrium
        # is to join the dominant side (momentum) or fade it (mean reversion)
        nash_strategy = self._calculate_nash_strategy(imbalance, whale_detected)
        
        return {
            'bid_volume': bid_volume,
            'ask_volume': ask_volume,
            'imbalance': round(imbalance, 4),
            'imbalance_pct': round(imbalance * 100, 2),
            'dominant_side': dominant_side,
            'whale_detected': whale_detected,
            'nash_strategy': nash_strategy,
            'spread': asks[0][0] - bids[0][0] if bids and asks else 0,
            'mid_price': (bids[0][0] + asks[0][0]) / 2 if bids and asks else 0
        }
    
    def _calculate_nash_strategy(self, imbalance: float, 
                                  whale_detected: bool) -> Dict:
        """
        Calculate Nash equilibrium strategy.
        """
        # If whale is buying (positive imbalance), retail should follow (momentum)
        # But if imbalance is extreme, it might be a trap (contrarian)
        
        if abs(imbalance) < 0.1:
            return {
                'action': 'WAIT',
                'reason': 'Market balanced - no clear advantage',
                'confidence': 0.3
            }
        
        if imbalance > 0.3:  # Strong buying pressure
            if whale_detected:
                return {
                    'action': 'BUY',
                    'reason': 'Follow whale accumulation',
                    'confidence': 0.7,
                    'order_type': 'LIMIT_ABOVE_BID'
                }
            else:
                return {
                    'action': 'BUY',
                    'reason': 'Momentum with order book support',
                    'confidence': 0.6,
                    'order_type': 'MARKET'
                }
        
        elif imbalance < -0.3:  # Strong selling pressure
            if whale_detected:
                return {
                    'action': 'SELL',
                    'reason': 'Follow whale distribution',
                    'confidence': 0.7,
                    'order_type': 'LIMIT_BELOW_ASK'
                }
            else:
                return {
                    'action': 'SELL',
                    'reason': 'Momentum with order book resistance',
                    'confidence': 0.6,
                    'order_type': 'MARKET'
                }
        
        elif imbalance > 0:
            return {
                'action': 'LEAN_BUY',
                'reason': 'Slight buyer advantage',
                'confidence': 0.5,
                'order_type': 'LIMIT_AT_BID'
            }
        else:
            return {
                'action': 'LEAN_SELL',
                'reason': 'Slight seller advantage',
                'confidence': 0.5,
                'order_type': 'LIMIT_AT_ASK'
            }
    
    def optimal_execution_game(self, order_size: float, total_volume: float,
                               urgency: str = 'medium') -> Dict:
        """
        Game theory approach to optimal execution.
        Balancing information leakage vs execution risk.
        """
        participation_rate = order_size / total_volume if total_volume > 0 else 1.0
        
        # If our order is large relative to volume, we're a "whale"
        is_large_order = participation_rate > 0.05
        
        # Urgency affects our strategy
        urgency_map = {
            'low': {'patience': 1.0, 'slices': 10, 'interval': 60},
            'medium': {'patience': 0.5, 'slices': 5, 'interval': 30},
            'high': {'patience': 0.2, 'slices': 2, 'interval': 10},
        }
        
        params = urgency_map.get(urgency, urgency_map['medium'])
        
        if is_large_order:
            strategy = {
                'type': 'ICEBERG',
                'visible_size': order_size * 0.1,
                'hidden_size': order_size * 0.9,
                'slices': params['slices'],
                'interval_seconds': params['interval'],
                'reason': 'Large order - hide size to minimize market impact'
            }
        else:
            strategy = {
                'type': 'LIMIT',
                'full_size': order_size,
                'reason': 'Small order - single limit order is optimal'
            }
        
        return {
            'order_size': order_size,
            'participation_rate': round(participation_rate * 100, 2),
            'is_large_order': is_large_order,
            'recommended_strategy': strategy,
            'expected_slippage_bps': self._estimate_slippage(participation_rate)
        }
    
    def _estimate_slippage(self, participation_rate: float) -> float:
        """
        Estimate expected slippage based on participation rate.
        """
        # Square-root market impact model
        impact = 0.1 * np.sqrt(participation_rate) * 10000  # in basis points
        return round(impact, 2)
    
    def evaluate_strategy_payoff(self, strategy: str, 
                                  market_condition: str) -> Dict:
        """
        Evaluate expected payoff of a strategy given market condition.
        """
        if strategy not in self.payoff_matrix:
            return {'error': f'Unknown strategy: {strategy}'}
        
        payoffs = self.payoff_matrix[strategy]
        
        if market_condition in payoffs:
            return {
                'strategy': strategy,
                'market_condition': market_condition,
                'expected_payoff': payoffs[market_condition],
                'recommendation': 'EXECUTE' if payoffs[market_condition] > 0.3 else 'RECONSIDER'
            }
        
        # If condition unknown, calculate expected value across all conditions
        avg_payoff = sum(payoffs.values()) / len(payoffs)
        return {
            'strategy': strategy,
            'market_condition': 'unknown',
            'expected_payoff': avg_payoff,
            'payoff_distribution': payoffs
        }
    
    def find_optimal_strategy(self, market_condition: str) -> Dict:
        """
        Find the optimal strategy for a given market condition.
        """
        best_strategy = None
        best_payoff = -float('inf')
        
        for strategy, payoffs in self.payoff_matrix.items():
            payoff = payoffs.get(market_condition, 0)
            if payoff > best_payoff:
                best_payoff = payoff
                best_strategy = strategy
        
        return {
            'market_condition': market_condition,
            'optimal_strategy': best_strategy,
            'expected_payoff': best_payoff,
            'all_strategies': {s: p.get(market_condition, 0) 
                             for s, p in self.payoff_matrix.items()}
        }
    
    def minimax_decision(self, our_options: List[str], 
                         opponent_options: List[str]) -> Dict:
        """
        Apply minimax algorithm for worst-case optimal decision.
        """
        # For each of our options, find the worst-case outcome
        # Then choose the option with the best worst-case
        
        results = {}
        
        for our_option in our_options:
            if our_option not in self.payoff_matrix:
                continue
            
            payoffs = self.payoff_matrix[our_option]
            worst_case = min(payoffs.values())
            results[our_option] = worst_case
        
        if not results:
            return {'error': 'No valid options'}
        
        # Minimax: choose the option with the maximum minimum payoff
        best_option = max(results.items(), key=lambda x: x[1])
        
        return {
            'minimax_strategy': best_option[0],
            'guaranteed_payoff': best_option[1],
            'all_worst_cases': results,
            'interpretation': 'This strategy maximizes your minimum guaranteed outcome'
        }
