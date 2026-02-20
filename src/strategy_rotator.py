"""
Multi-Strategy Rotation System
Automatically rotates between strategies based on performance and market conditions.
"""
import numpy as np
from datetime import datetime, timedelta
from src.database_manager import DatabaseManager


class StrategyRotator:
    """
    Manages multiple trading strategies and rotates based on performance.
    Allocates capital to best-performing strategies.
    """
    
    def __init__(self, db: DatabaseManager = None):
        self.db = db or DatabaseManager()
        
        # Available strategies
        self.strategies = {
            'scalping': {
                'name': 'Scalping',
                'timeframe': '5m',
                'hold_minutes': 30,
                'tp_pct': 0.015,
                'sl_pct': 0.008,
                'enabled': True,
                'weight': 0.25
            },
            'swing': {
                'name': 'Swing Trading',
                'timeframe': '4h',
                'hold_minutes': 1440,  # 24 hours
                'tp_pct': 0.05,
                'sl_pct': 0.02,
                'enabled': True,
                'weight': 0.25
            },
            'trend_following': {
                'name': 'Trend Following',
                'timeframe': '1h',
                'hold_minutes': 480,  # 8 hours
                'tp_pct': 0.03,
                'sl_pct': 0.015,
                'enabled': True,
                'weight': 0.25
            },
            'mean_reversion': {
                'name': 'Mean Reversion',
                'timeframe': '15m',
                'hold_minutes': 60,
                'tp_pct': 0.02,
                'sl_pct': 0.01,
                'enabled': True,
                'weight': 0.25
            }
        }
        
        # Performance tracking
        self.strategy_stats = {name: {'trades': 0, 'wins': 0, 'pnl': 0} 
                              for name in self.strategies}
        
        # Rotation settings
        self.min_trades_for_eval = 10
        self.rotation_period_days = 7
        self.last_rotation = datetime.now()
        
        # Load historical performance
        self._load_performance()
    
    def _load_performance(self):
        """
        Load strategy performance from trade history.
        """
        try:
            trades = self.db.get_all_trades()
            closed = [t for t in trades if t['status'] == 'CLOSED']
            
            for trade in closed:
                strategy = trade.get('strategy', 'scalping')
                if strategy in self.strategy_stats:
                    self.strategy_stats[strategy]['trades'] += 1
                    self.strategy_stats[strategy]['pnl'] += trade.get('pnl', 0)
                    if trade.get('pnl', 0) > 0:
                        self.strategy_stats[strategy]['wins'] += 1
        except:
            pass
    
    def get_strategy_performance(self) -> dict:
        """
        Calculate performance metrics for each strategy.
        """
        performance = {}
        
        for name, stats in self.strategy_stats.items():
            trades = stats['trades']
            wins = stats['wins']
            pnl = stats['pnl']
            
            if trades >= self.min_trades_for_eval:
                win_rate = wins / trades if trades > 0 else 0
                avg_pnl = pnl / trades if trades > 0 else 0
                
                # Calculate score (combination of win rate and profitability)
                score = (win_rate * 50) + (min(avg_pnl, 10) * 5)
            else:
                win_rate = 0.5
                avg_pnl = 0
                score = 50  # Neutral for untested
            
            performance[name] = {
                'trades': trades,
                'win_rate': round(win_rate * 100, 1),
                'total_pnl': round(pnl, 2),
                'avg_pnl': round(avg_pnl, 2),
                'score': round(score, 1),
                'enabled': self.strategies[name]['enabled']
            }
        
        return performance
    
    def rotate_strategies(self):
        """
        Rotate strategy weights based on performance.
        """
        performance = self.get_strategy_performance()
        
        # Disable strategies with negative score
        total_score = 0
        for name, perf in performance.items():
            if perf['trades'] >= self.min_trades_for_eval:
                if perf['score'] < 30:
                    self.strategies[name]['enabled'] = False
                    self.strategies[name]['weight'] = 0
                else:
                    self.strategies[name]['enabled'] = True
                    total_score += perf['score']
        
        # Redistribute weights proportionally to score
        if total_score > 0:
            for name, perf in performance.items():
                if self.strategies[name]['enabled']:
                    self.strategies[name]['weight'] = perf['score'] / total_score
        
        self.last_rotation = datetime.now()
        
        return self.get_strategy_weights()
    
    def get_strategy_weights(self) -> dict:
        """
        Get current strategy weights.
        """
        return {name: {
            'weight': round(strat['weight'], 3),
            'enabled': strat['enabled'],
            'name': strat['name']
        } for name, strat in self.strategies.items()}
    
    def get_best_strategy(self, market_regime: str = 'NEUTRAL') -> str:
        """
        Get best strategy for current market conditions.
        """
        # Map market regime to preferred strategies
        regime_map = {
            'TRENDING_UP': ['trend_following', 'swing'],
            'TRENDING_DOWN': ['mean_reversion', 'scalping'],
            'RANGING': ['mean_reversion', 'scalping'],
            'NEUTRAL': ['scalping', 'swing']
        }
        
        preferred = regime_map.get(market_regime, ['scalping'])
        
        # Find best performing among preferred
        performance = self.get_strategy_performance()
        
        best_strategy = 'scalping'
        best_score = 0
        
        for name in preferred:
            if name in performance and self.strategies[name]['enabled']:
                if performance[name]['score'] > best_score:
                    best_score = performance[name]['score']
                    best_strategy = name
        
        return best_strategy
    
    def get_strategy_params(self, strategy_name: str) -> dict:
        """
        Get parameters for a specific strategy.
        """
        if strategy_name not in self.strategies:
            strategy_name = 'scalping'
        
        return self.strategies[strategy_name].copy()
    
    def record_trade(self, strategy_name: str, pnl: float):
        """
        Record a trade result for strategy tracking.
        """
        if strategy_name not in self.strategy_stats:
            strategy_name = 'scalping'
        
        self.strategy_stats[strategy_name]['trades'] += 1
        self.strategy_stats[strategy_name]['pnl'] += pnl
        if pnl > 0:
            self.strategy_stats[strategy_name]['wins'] += 1
        
        # Check if rotation is due
        if (datetime.now() - self.last_rotation).days >= self.rotation_period_days:
            self.rotate_strategies()
    
    def should_trade_strategy(self, strategy_name: str) -> bool:
        """
        Check if a strategy is enabled and has sufficient allocation.
        """
        if strategy_name not in self.strategies:
            return False
        
        return (self.strategies[strategy_name]['enabled'] and 
                self.strategies[strategy_name]['weight'] > 0.05)
