"""
Self-Optimization Engine
Automatically backtests, optimizes, and A/B tests strategies.
"""
import json
import random
from datetime import datetime, timedelta
from src.advanced_backtester import AdvancedBacktester
from src.database_manager import DatabaseManager


class SelfOptimizer:
    """
    Continuously optimizes trading parameters based on performance.
    Features:
    - Automatic weekly backtesting
    - Parameter auto-tuning
    - Strategy A/B testing
    """
    
    def __init__(self, db: DatabaseManager = None):
        self.db = db or DatabaseManager()
        self.backtester = AdvancedBacktester()
        
        # Current best parameters
        self.best_params = {
            'threshold': 3.0,
            'stop_loss_pct': 0.015,
            'take_profit_pct': 0.05,
            'timeframe': '5m'
        }
        
        # Parameter search ranges
        self.param_ranges = {
            'threshold': [2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0],
            'stop_loss_pct': [0.01, 0.015, 0.02, 0.025],
            'take_profit_pct': [0.03, 0.04, 0.05, 0.06, 0.08],
            'timeframe': ['1m', '5m', '15m', '1h']
        }
        
        # Optimization history
        self.optimization_history = []
        self.last_optimization = None
        self.optimization_interval_days = 7
        
        # A/B testing
        self.ab_tests = {}
        self.ab_test_duration_days = 3
    
    def should_optimize(self) -> bool:
        """
        Check if optimization is due.
        """
        if self.last_optimization is None:
            return True
        
        days_since = (datetime.now() - self.last_optimization).days
        return days_since >= self.optimization_interval_days
    
    def run_optimization(self, symbol: str = 'BTC/USDT') -> dict:
        """
        Run full parameter optimization.
        """
        print(f"[OPTIMIZER] Starting optimization for {symbol}...")
        
        results = []
        
        # Grid search over parameters
        for threshold in self.param_ranges['threshold']:
            for sl in self.param_ranges['stop_loss_pct']:
                for tp in self.param_ranges['take_profit_pct']:
                    try:
                        result = self.backtester.run_full_backtest(
                            symbol,
                            timeframe='1h',
                            days=30,
                            threshold=threshold,
                            stop_loss=sl,
                            take_profit=tp
                        )
                        
                        if 'error' not in result:
                            results.append({
                                'params': {
                                    'threshold': threshold,
                                    'stop_loss_pct': sl,
                                    'take_profit_pct': tp
                                },
                                'sharpe': result.get('sharpe_ratio', 0),
                                'win_rate': result.get('win_rate', 0),
                                'return': result.get('total_return_pct', 0),
                                'trades': result.get('total_trades', 0)
                            })
                    except:
                        continue
        
        if not results:
            return {'error': 'No valid results'}
        
        # Find best by Sharpe ratio
        best = max(results, key=lambda x: x['sharpe'])
        
        # Update best params if improvement
        if best['sharpe'] > 0:
            old_params = self.best_params.copy()
            self.best_params.update(best['params'])
            
            self.optimization_history.append({
                'timestamp': datetime.now().isoformat(),
                'old_params': old_params,
                'new_params': self.best_params.copy(),
                'improvement': {
                    'sharpe': best['sharpe'],
                    'win_rate': best['win_rate']
                }
            })
        
        self.last_optimization = datetime.now()
        
        return {
            'status': 'COMPLETED',
            'best_params': best['params'],
            'performance': {
                'sharpe': best['sharpe'],
                'win_rate': best['win_rate'],
                'return': best['return']
            },
            'tested_combinations': len(results)
        }
    
    def start_ab_test(self, param_name: str, variant_values: list) -> str:
        """
        Start an A/B test for a parameter.
        """
        test_id = f"ab_{param_name}_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        self.ab_tests[test_id] = {
            'param': param_name,
            'variants': variant_values,
            'current_variant': 0,
            'results': {v: {'trades': 0, 'pnl': 0, 'wins': 0} for v in variant_values},
            'start_time': datetime.now().isoformat(),
            'status': 'RUNNING'
        }
        
        return test_id
    
    def get_ab_test_param(self, test_id: str) -> any:
        """
        Get current variant value for A/B test.
        """
        if test_id not in self.ab_tests:
            return None
        
        test = self.ab_tests[test_id]
        return test['variants'][test['current_variant']]
    
    def record_ab_test_result(self, test_id: str, pnl: float):
        """
        Record a trade result for A/B test.
        """
        if test_id not in self.ab_tests:
            return
        
        test = self.ab_tests[test_id]
        variant = test['variants'][test['current_variant']]
        
        test['results'][variant]['trades'] += 1
        test['results'][variant]['pnl'] += pnl
        if pnl > 0:
            test['results'][variant]['wins'] += 1
        
        # Rotate to next variant
        test['current_variant'] = (test['current_variant'] + 1) % len(test['variants'])
    
    def conclude_ab_test(self, test_id: str) -> dict:
        """
        Conclude A/B test and determine winner.
        """
        if test_id not in self.ab_tests:
            return {'error': 'Test not found'}
        
        test = self.ab_tests[test_id]
        
        # Calculate metrics for each variant
        variant_metrics = {}
        for variant, data in test['results'].items():
            trades = data['trades']
            if trades > 0:
                win_rate = data['wins'] / trades
                avg_pnl = data['pnl'] / trades
                variant_metrics[variant] = {
                    'trades': trades,
                    'win_rate': round(win_rate * 100, 1),
                    'total_pnl': round(data['pnl'], 2),
                    'avg_pnl': round(avg_pnl, 2)
                }
        
        if not variant_metrics:
            return {'error': 'No data collected'}
        
        # Winner by Sharpe-like metric
        winner = max(variant_metrics.keys(), 
                    key=lambda v: variant_metrics[v]['avg_pnl'])
        
        test['status'] = 'COMPLETED'
        test['winner'] = winner
        
        # Update best params if winner is better
        if variant_metrics[winner]['avg_pnl'] > 0:
            self.best_params[test['param']] = winner
        
        return {
            'test_id': test_id,
            'param': test['param'],
            'winner': winner,
            'results': variant_metrics,
            'recommendation': f"Use {test['param']}={winner}"
        }
    
    def analyze_recent_performance(self, days: int = 7) -> dict:
        """
        Analyze recent trading performance.
        """
        trades = self.db.get_all_trades()
        cutoff = datetime.now() - timedelta(days=days)
        
        recent = [t for t in trades 
                 if t['status'] == 'CLOSED' and 
                 t.get('exit_time') and 
                 datetime.fromisoformat(t['exit_time']) > cutoff]
        
        if not recent:
            return {'status': 'No recent trades'}
        
        wins = [t for t in recent if t.get('pnl', 0) > 0]
        losses = [t for t in recent if t.get('pnl', 0) < 0]
        
        total_pnl = sum(t.get('pnl', 0) for t in recent)
        
        return {
            'period_days': days,
            'total_trades': len(recent),
            'wins': len(wins),
            'losses': len(losses),
            'win_rate': round(len(wins) / len(recent) * 100, 1) if recent else 0,
            'total_pnl': round(total_pnl, 2),
            'avg_pnl': round(total_pnl / len(recent), 2) if recent else 0,
            'needs_optimization': len(wins) / len(recent) < 0.5 if recent else False
        }
    
    def suggest_improvements(self) -> list:
        """
        Analyze performance and suggest improvements.
        """
        perf = self.analyze_recent_performance()
        suggestions = []
        
        if perf.get('win_rate', 50) < 50:
            suggestions.append({
                'issue': 'Low win rate',
                'suggestion': 'Increase signal threshold',
                'action': {'threshold': min(self.best_params['threshold'] + 0.5, 5.0)}
            })
        
        if perf.get('avg_pnl', 0) < 0:
            suggestions.append({
                'issue': 'Negative average P&L',
                'suggestion': 'Widen take profit, tighten stop loss',
                'action': {
                    'take_profit_pct': min(self.best_params['take_profit_pct'] * 1.2, 0.10),
                    'stop_loss_pct': max(self.best_params['stop_loss_pct'] * 0.8, 0.008)
                }
            })
        
        if perf.get('total_trades', 0) < 5:
            suggestions.append({
                'issue': 'Too few trades',
                'suggestion': 'Lower threshold for more signals',
                'action': {'threshold': max(self.best_params['threshold'] - 0.5, 2.0)}
            })
            
        # ============ FIX 60: REGIME-AWARE OPTIMIZER ============
        try:
            from src.trade_analytics import TradeAnalytics
            analytics = TradeAnalytics(self.db)
            analytics.trades = self.db.get_all_trades()
            regime_perf = analytics.get_regime_performance()
            
            # 1. Ranging Weakness -> Tighter TP
            if regime_perf.get('RANGING', 0) < -10:
                suggestions.append({
                    'issue': 'Losing in RANGING markets',
                    'suggestion': 'Tighten TP to capture smaller moves',
                    'action': {'take_profit_pct': 0.03}
                })
            
            # 2. Volatility Weakness -> Wider Stops
            if regime_perf.get('VOLATILE', 0) < -10:
                suggestions.append({
                    'issue': 'Losing in VOLATILE markets (Stop hunts)',
                    'suggestion': 'Widen Stop Loss',
                    'action': {'stop_loss_pct': 0.03}
                })
        except Exception as e:
            print(f"[OPTIMIZER] Regime analysis failed: {e}")
        
        return suggestions
    
    def auto_adjust(self) -> dict:
        """
        Automatically adjust parameters based on recent performance.
        """
        suggestions = self.suggest_improvements()
        
        if not suggestions:
            return {'status': 'No adjustments needed', 'params': self.best_params}
        
        # Apply first suggestion
        adjustment = suggestions[0]
        for param, value in adjustment['action'].items():
            self.best_params[param] = value
        
        return {
            'status': 'Adjusted',
            'reason': adjustment['issue'],
            'change': adjustment['action'],
            'new_params': self.best_params.copy()
        }
    
    def get_current_params(self) -> dict:
        """
        Get current optimized parameters.
        """
        return self.best_params.copy()
    
    def save_state(self, filename: str = 'optimizer_state.json'):
        """
        Save optimizer state.
        """
        state = {
            'best_params': self.best_params,
            'last_optimization': self.last_optimization.isoformat() if self.last_optimization else None,
            'history': self.optimization_history[-10:]  # Keep last 10
        }
        
        with open(filename, 'w') as f:
            json.dump(state, f, indent=2)
    
    def load_state(self, filename: str = 'optimizer_state.json'):
        """
        Load optimizer state.
        """
        try:
            with open(filename, 'r') as f:
                state = json.load(f)
                self.best_params = state.get('best_params', self.best_params)
                if state.get('last_optimization'):
                    self.last_optimization = datetime.fromisoformat(state['last_optimization'])
                self.optimization_history = state.get('history', [])
        except FileNotFoundError:
            pass
