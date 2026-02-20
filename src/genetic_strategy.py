"""
Genetic Algorithm Strategy Generator
Evolve trading strategies automatically.
"""
import random
import numpy as np
from typing import List, Dict
from datetime import datetime


class StrategyDNA:
    """
    Represents a trading strategy as DNA.
    """
    
    def __init__(self):
        # Strategy genes
        self.genes = {
            'ema_fast': random.randint(5, 30),
            'ema_slow': random.randint(30, 100),
            'rsi_period': random.randint(7, 21),
            'rsi_oversold': random.randint(20, 40),
            'rsi_overbought': random.randint(60, 80),
            'atr_period': random.randint(10, 20),
            'stop_loss_atr': random.uniform(1.0, 3.0),
            'take_profit_atr': random.uniform(1.5, 4.0),
            'volume_threshold': random.uniform(1.0, 3.0),
            'trend_strength': random.uniform(0.1, 0.5),
            'entry_delay': random.randint(0, 5),
            'exit_delay': random.randint(0, 3),
            'max_hold_candles': random.randint(10, 100),
            'use_macd': random.choice([True, False]),
            'use_bb': random.choice([True, False]),
        }
        
        self.fitness = 0
        self.id = f"strategy_{random.randint(1000, 9999)}"
    
    def mutate(self, mutation_rate: float = 0.1):
        """
        Randomly mutate genes.
        """
        for gene in self.genes:
            if random.random() < mutation_rate:
                if isinstance(self.genes[gene], int):
                    self.genes[gene] += random.randint(-5, 5)
                    self.genes[gene] = max(1, self.genes[gene])
                elif isinstance(self.genes[gene], float):
                    self.genes[gene] += random.uniform(-0.2, 0.2)
                    self.genes[gene] = max(0.1, self.genes[gene])
                elif isinstance(self.genes[gene], bool):
                    self.genes[gene] = not self.genes[gene]
    
    def crossover(self, other: 'StrategyDNA') -> 'StrategyDNA':
        """
        Crossover with another strategy.
        """
        child = StrategyDNA()
        
        for gene in self.genes:
            if random.random() < 0.5:
                child.genes[gene] = self.genes[gene]
            else:
                child.genes[gene] = other.genes[gene]
        
        return child
    
    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'genes': self.genes.copy(),
            'fitness': self.fitness
        }


class GeneticStrategyGenerator:
    """
    Generate trading strategies using genetic algorithms.
    Features:
    - Population evolution
    - Fitness through backtesting
    - Automatic strategy creation
    """
    
    def __init__(self, backtester=None):
        self.backtester = backtester
        
        # Population
        self.population: List[StrategyDNA] = []
        self.population_size = 20
        
        # Evolution settings
        self.mutation_rate = 0.1
        self.elite_count = 2
        self.generations = 0
        
        # Best strategies found
        self.hall_of_fame: List[StrategyDNA] = []
    
    def initialize_population(self):
        """
        Create initial random population.
        """
        self.population = [StrategyDNA() for _ in range(self.population_size)]
        print(f"[GENETIC] Initialized population of {self.population_size} strategies")
    
    def evaluate_fitness(self, strategy: StrategyDNA, df) -> float:
        """
        Evaluate strategy fitness through backtesting.
        """
        # Simple fitness function based on simulated trading
        try:
            genes = strategy.genes
            
            # Add indicators
            df = df.copy()
            df['ema_fast'] = df['close'].ewm(span=genes['ema_fast']).mean()
            df['ema_slow'] = df['close'].ewm(span=genes['ema_slow']).mean()
            
            # Calculate RSI
            delta = df['close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(genes['rsi_period']).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(genes['rsi_period']).mean()
            rs = gain / loss
            df['rsi'] = 100 - (100 / (1 + rs))
            
            # Simulate trades
            trades = []
            position = None
            
            for i in range(genes['ema_slow'] + 10, len(df)):
                row = df.iloc[i]
                
                # Entry signal
                if position is None:
                    if (row['ema_fast'] > row['ema_slow'] and 
                        row['rsi'] < genes['rsi_oversold'] + 20):
                        position = {'entry': row['close'], 'entry_idx': i}
                
                # Exit signal
                elif position is not None:
                    hold_time = i - position['entry_idx']
                    pnl_pct = (row['close'] - position['entry']) / position['entry']
                    
                    # Take profit or stop loss
                    if pnl_pct > genes['take_profit_atr'] * 0.01:
                        trades.append(pnl_pct)
                        position = None
                    elif pnl_pct < -genes['stop_loss_atr'] * 0.01:
                        trades.append(pnl_pct)
                        position = None
                    elif hold_time > genes['max_hold_candles']:
                        trades.append(pnl_pct)
                        position = None
            
            # Calculate fitness
            if not trades:
                return 0
            
            win_rate = sum(1 for t in trades if t > 0) / len(trades)
            avg_profit = np.mean(trades)
            profit_factor = sum(t for t in trades if t > 0) / abs(sum(t for t in trades if t < 0) or 1)
            
            # Composite fitness
            fitness = (win_rate * 0.3 + 
                      min(avg_profit * 10, 1) * 0.3 + 
                      min(profit_factor / 5, 1) * 0.4)
            
            return max(0, fitness)
            
        except Exception as e:
            return 0
    
    def evolve(self, df, generations: int = 10) -> dict:
        """
        Evolve the population.
        """
        if not self.population:
            self.initialize_population()
        
        for gen in range(generations):
            # Evaluate fitness
            for strategy in self.population:
                strategy.fitness = self.evaluate_fitness(strategy, df)
            
            # Sort by fitness
            self.population.sort(key=lambda x: x.fitness, reverse=True)
            
            # Update hall of fame
            if self.population[0].fitness > 0:
                self.hall_of_fame.append(self.population[0])
                self.hall_of_fame.sort(key=lambda x: x.fitness, reverse=True)
                self.hall_of_fame = self.hall_of_fame[:5]
            
            # Create new population
            new_population = []
            
            # Keep elite
            for i in range(self.elite_count):
                new_population.append(self.population[i])
            
            # Crossover and mutation
            while len(new_population) < self.population_size:
                # Tournament selection
                parent1 = max(random.sample(self.population[:10], 3), key=lambda x: x.fitness)
                parent2 = max(random.sample(self.population[:10], 3), key=lambda x: x.fitness)
                
                child = parent1.crossover(parent2)
                child.mutate(self.mutation_rate)
                new_population.append(child)
            
            self.population = new_population
            self.generations += 1
        
        return {
            'generations': self.generations,
            'best_fitness': self.population[0].fitness if self.population else 0,
            'best_strategy': self.population[0].to_dict() if self.population else None
        }
    
    def get_best_strategy(self) -> dict:
        """
        Get the best evolved strategy.
        """
        if self.hall_of_fame:
            return self.hall_of_fame[0].to_dict()
        elif self.population:
            return max(self.population, key=lambda x: x.fitness).to_dict()
        return None
    
    def get_strategy_signal(self, df, strategy: dict = None) -> str:
        """
        Get trading signal from a strategy.
        """
        if not strategy:
            strategy = self.get_best_strategy()
        
        if not strategy:
            return 'NEUTRAL'
        
        genes = strategy['genes']
        
        try:
            # Calculate indicators
            ema_fast = df['close'].ewm(span=genes['ema_fast']).mean().iloc[-1]
            ema_slow = df['close'].ewm(span=genes['ema_slow']).mean().iloc[-1]
            
            delta = df['close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(genes['rsi_period']).mean().iloc[-1]
            loss = (-delta.where(delta < 0, 0)).rolling(genes['rsi_period']).mean().iloc[-1]
            rsi = 100 - (100 / (1 + gain/loss)) if loss != 0 else 50
            
            # Generate signal
            if ema_fast > ema_slow and rsi < genes['rsi_oversold'] + 20:
                return 'BUY'
            elif ema_fast < ema_slow and rsi > genes['rsi_overbought'] - 20:
                return 'SELL'
            
            return 'NEUTRAL'
            
        except:
            return 'NEUTRAL'
    
    def save_population(self, filename: str = 'evolved_strategies.json'):
        """
        Save population to file.
        """
        import json
        
        data = [s.to_dict() for s in self.population]
        with open(filename, 'w') as f:
            json.dump(data, f)
    
    def get_stats(self) -> dict:
        """
        Get evolution statistics.
        """
        if not self.population:
            return {'status': 'Not initialized'}
        
        fitnesses = [s.fitness for s in self.population]
        
        return {
            'generations': self.generations,
            'population_size': len(self.population),
            'best_fitness': round(max(fitnesses), 4),
            'avg_fitness': round(np.mean(fitnesses), 4),
            'hall_of_fame_size': len(self.hall_of_fame)
        }
