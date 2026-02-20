"""
Self-Evolving Strategy DNA
True autonomous strategy evolution based on performance.
"""
import json
import random
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List


class StrategyGene:
    """
    Single strategy gene with mutable parameters.
    """
    
    def __init__(self, name: str, params: dict):
        self.name = name
        self.params = params
        self.performance = 0
        self.trades = 0
        self.wins = 0
        self.created = datetime.now()
        self.mutations = 0
    
    def mutate(self, mutation_strength: float = 0.1):
        """
        Mutate parameters.
        """
        for key, value in self.params.items():
            if random.random() < 0.3:  # 30% chance to mutate each param
                if isinstance(value, int):
                    change = int(value * mutation_strength * random.choice([-1, 1]))
                    self.params[key] = max(1, value + change)
                elif isinstance(value, float):
                    change = value * mutation_strength * random.choice([-1, 1])
                    self.params[key] = max(0.001, value + change)
                elif isinstance(value, bool):
                    self.params[key] = not value
        
        self.mutations += 1
    
    def get_win_rate(self) -> float:
        return self.wins / self.trades if self.trades > 0 else 0
    
    def to_dict(self) -> dict:
        return {
            'name': self.name,
            'params': self.params.copy(),
            'performance': self.performance,
            'trades': self.trades,
            'wins': self.wins,
            'win_rate': round(self.get_win_rate() * 100, 1),
            'mutations': self.mutations
        }


class SelfEvolvingStrategy:
    """
    Self-evolving strategy that improves over time.
    Features:
    - Automatic parameter optimization
    - Performance-based evolution
    - Strategy merging
    - Continuous improvement
    """
    
    def __init__(self, db=None):
        self.db = db
        
        # Active strategy genes
        self.genes: Dict[str, StrategyGene] = {}
        
        # Evolution settings
        self.mutation_rate = 0.2
        self.elite_survival = 0.3     # Top 30% survive
        self.min_trades_for_eval = 10
        
        # Evolution tracking
        self.generation = 0
        self.evolution_history: List[dict] = []
        
        # Initialize default genes
        self._init_default_genes()
    
    def _init_default_genes(self):
        """
        Initialize with default strategy genes.
        """
        default_strategies = [
            {
                'name': 'ema_crossover',
                'params': {
                    'fast_period': 9,
                    'slow_period': 21,
                    'signal_strength': 0.002
                }
            },
            {
                'name': 'rsi_reversal',
                'params': {
                    'period': 14,
                    'oversold': 30,
                    'overbought': 70
                }
            },
            {
                'name': 'breakout',
                'params': {
                    'lookback': 20,
                    'threshold': 0.02,
                    'volume_mult': 1.5
                }
            },
            {
                'name': 'mean_reversion',
                'params': {
                    'bb_period': 20,
                    'bb_std': 2.0,
                    'rsi_confirm': True
                }
            },
            {
                'name': 'momentum',
                'params': {
                    'mom_period': 10,
                    'threshold': 0.01,
                    'use_volume': True
                }
            }
        ]
        
        for strat in default_strategies:
            gene = StrategyGene(strat['name'], strat['params'])
            self.genes[strat['name']] = gene
    
    def record_trade(self, strategy_name: str, pnl: float):
        """
        Record trade result for a strategy.
        """
        if strategy_name not in self.genes:
            return
        
        gene = self.genes[strategy_name]
        gene.trades += 1
        gene.performance += pnl
        
        if pnl > 0:
            gene.wins += 1
    
    def evolve(self) -> dict:
        """
        Evolve strategies based on performance.
        """
        self.generation += 1
        
        # Evaluate all genes
        evaluated = []
        for name, gene in self.genes.items():
            if gene.trades >= self.min_trades_for_eval:
                score = self._fitness_score(gene)
                evaluated.append((name, gene, score))
        
        if len(evaluated) < 2:
            return {
                'status': 'NOT_ENOUGH_DATA',
                'message': f'Need more trades for evaluation'
            }
        
        # Sort by fitness
        evaluated.sort(key=lambda x: x[2], reverse=True)
        
        # Keep elite
        elite_count = max(1, int(len(evaluated) * self.elite_survival))
        elite = evaluated[:elite_count]
        
        # Kill worst performers
        worst = evaluated[-elite_count:]
        for name, gene, score in worst:
            if gene.performance < 0 and gene.trades > 20:
                # Create mutated version of top performer
                best_gene = elite[0][1]
                new_gene = StrategyGene(
                    f"{gene.name}_v{self.generation}",
                    best_gene.params.copy()
                )
                new_gene.mutate(self.mutation_rate)
                
                # Replace
                del self.genes[name]
                self.genes[new_gene.name] = new_gene
        
        # Mutate mid-performers
        for name, gene, score in evaluated[elite_count:-elite_count]:
            gene.mutate(self.mutation_rate * 0.5)
        
        # Record evolution
        evolution_record = {
            'generation': self.generation,
            'timestamp': datetime.now().isoformat(),
            'best_strategy': elite[0][0],
            'best_score': round(elite[0][2], 4),
            'strategies_evolved': len(self.genes)
        }
        self.evolution_history.append(evolution_record)
        
        return evolution_record
    
    def _fitness_score(self, gene: StrategyGene) -> float:
        """
        Calculate fitness score for a gene.
        """
        if gene.trades == 0:
            return 0
        
        win_rate = gene.get_win_rate()
        avg_pnl = gene.performance / gene.trades
        
        # Composite score
        score = (win_rate * 0.4) + (min(avg_pnl / 100, 1) * 0.4) + (min(gene.trades / 50, 1) * 0.2)
        
        return score
    
    def get_best_strategy(self) -> dict:
        """
        Get the current best performing strategy.
        """
        best = None
        best_score = -float('inf')
        
        for name, gene in self.genes.items():
            if gene.trades >= self.min_trades_for_eval:
                score = self._fitness_score(gene)
                if score > best_score:
                    best_score = score
                    best = gene
        
        if best:
            return best.to_dict()
        
        return {'message': 'No strategy evaluated yet'}
    
    def get_strategy_params(self, strategy_name: str) -> dict:
        """
        Get current parameters for a strategy.
        """
        if strategy_name in self.genes:
            return self.genes[strategy_name].params.copy()
        return {}
    
    def get_signal(self, strategy_name: str, df) -> str:
        """
        Get trading signal from a strategy.
        """
        if strategy_name not in self.genes:
            return 'NEUTRAL'
        
        params = self.genes[strategy_name].params
        
        try:
            if 'ema' in strategy_name.lower():
                return self._ema_signal(df, params)
            elif 'rsi' in strategy_name.lower():
                return self._rsi_signal(df, params)
            elif 'breakout' in strategy_name.lower():
                return self._breakout_signal(df, params)
            else:
                return 'NEUTRAL'
        except:
            return 'NEUTRAL'
    
    def _ema_signal(self, df, params) -> str:
        fast = df['close'].ewm(span=params.get('fast_period', 9)).mean().iloc[-1]
        slow = df['close'].ewm(span=params.get('slow_period', 21)).mean().iloc[-1]
        
        diff = (fast - slow) / slow
        threshold = params.get('signal_strength', 0.002)
        
        if diff > threshold:
            return 'BUY'
        elif diff < -threshold:
            return 'SELL'
        return 'NEUTRAL'
    
    def _rsi_signal(self, df, params) -> str:
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(params.get('period', 14)).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(params.get('period', 14)).mean()
        rs = gain / loss
        rsi = (100 - (100 / (1 + rs))).iloc[-1]
        
        if rsi < params.get('oversold', 30):
            return 'BUY'
        elif rsi > params.get('overbought', 70):
            return 'SELL'
        return 'NEUTRAL'
    
    def _breakout_signal(self, df, params) -> str:
        lookback = params.get('lookback', 20)
        threshold = params.get('threshold', 0.02)
        
        high = df['high'].rolling(lookback).max().iloc[-2]
        low = df['low'].rolling(lookback).min().iloc[-2]
        close = df['close'].iloc[-1]
        
        if close > high * (1 + threshold):
            return 'BUY'
        elif close < low * (1 - threshold):
            return 'SELL'
        return 'NEUTRAL'
    
    def merge_strategies(self, name1: str, name2: str) -> dict:
        """
        Merge two strategies into a new hybrid.
        """
        if name1 not in self.genes or name2 not in self.genes:
            return {'error': 'Strategy not found'}
        
        gene1 = self.genes[name1]
        gene2 = self.genes[name2]
        
        # Merge parameters
        merged_params = {}
        all_keys = set(gene1.params.keys()) | set(gene2.params.keys())
        
        for key in all_keys:
            if key in gene1.params and key in gene2.params:
                # Average numeric values
                v1, v2 = gene1.params[key], gene2.params[key]
                if isinstance(v1, (int, float)) and isinstance(v2, (int, float)):
                    merged_params[key] = (v1 + v2) / 2
                    if isinstance(v1, int):
                        merged_params[key] = int(merged_params[key])
                else:
                    merged_params[key] = random.choice([v1, v2])
            elif key in gene1.params:
                merged_params[key] = gene1.params[key]
            else:
                merged_params[key] = gene2.params[key]
        
        # Create hybrid
        hybrid_name = f"hybrid_{name1[:4]}_{name2[:4]}"
        hybrid = StrategyGene(hybrid_name, merged_params)
        self.genes[hybrid_name] = hybrid
        
        return hybrid.to_dict()
    
    def get_all_strategies(self) -> List[dict]:
        """
        Get all strategies with performance.
        """
        return [gene.to_dict() for gene in self.genes.values()]
    
    def get_evolution_history(self) -> List[dict]:
        """
        Get evolution history.
        """
        return self.evolution_history[-20:]
    
    def auto_evolve(self, min_generation_trades: int = 50) -> dict:
        """
        Automatically evolve when enough trades accumulated.
        """
        total_trades = sum(g.trades for g in self.genes.values())
        expected_trades = self.generation * min_generation_trades
        
        if total_trades >= expected_trades + min_generation_trades:
            return self.evolve()
        
        return {
            'status': 'WAITING',
            'trades_until_evolution': expected_trades + min_generation_trades - total_trades
        }
    
    def save(self, filename: str = 'evolved_strategies.json'):
        """
        Save all strategies to file.
        """
        data = {
            'generation': self.generation,
            'strategies': [g.to_dict() for g in self.genes.values()],
            'history': self.evolution_history
        }
        
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)
    
    def load(self, filename: str = 'evolved_strategies.json'):
        """
        Load strategies from file.
        """
        try:
            with open(filename, 'r') as f:
                data = json.load(f)
            
            self.generation = data.get('generation', 0)
            self.evolution_history = data.get('history', [])
            
            for strat in data.get('strategies', []):
                gene = StrategyGene(strat['name'], strat['params'])
                gene.performance = strat.get('performance', 0)
                gene.trades = strat.get('trades', 0)
                gene.wins = strat.get('wins', 0)
                gene.mutations = strat.get('mutations', 0)
                self.genes[strat['name']] = gene
                
        except FileNotFoundError:
            pass
