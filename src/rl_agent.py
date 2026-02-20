"""
Reinforcement Learning Trading Agent
Learns and adapts trading strategy from its own experience.
"""
import numpy as np
import pickle
from collections import deque
from datetime import datetime
import random


class RLTradingAgent:
    """
    Reinforcement Learning agent that learns optimal trading actions.
    Uses Q-learning with experience replay for continuous improvement.
    """
    
    def __init__(self, state_size: int = 20, action_size: int = 3):
        """
        Args:
            state_size: Number of features in state
            action_size: Number of actions (0=HOLD, 1=BUY, 2=SELL)
        """
        self.state_size = state_size
        self.action_size = action_size
        
        # Q-learning parameters
        self.gamma = 0.95        # Discount factor
        self.epsilon = 1.0       # Exploration rate
        self.epsilon_min = 0.01
        self.epsilon_decay = 0.995
        self.learning_rate = 0.001
        
        # Experience replay
        self.memory = deque(maxlen=10000)
        self.batch_size = 32
        
        # Q-table (for simpler implementation)
        # In production, use neural network
        self.q_table = {}
        
        # Performance tracking
        self.episode_rewards = []
        self.actions_taken = []
        
        # Model path
        self.model_path = 'models/rl_agent.pkl'
        self._load_model()
    
    def _discretize_state(self, state: np.ndarray) -> tuple:
        """
        Discretize continuous state for Q-table lookup.
        """
        # Bin continuous values
        discretized = []
        for val in state:
            if val < -0.5:
                discretized.append(-1)
            elif val > 0.5:
                discretized.append(1)
            else:
                discretized.append(0)
        return tuple(discretized)
    
    def get_state(self, df, position_held: bool = False) -> np.ndarray:
        """
        Extract state features from market data.
        """
        if df.empty or len(df) < 20:
            return np.zeros(self.state_size)
        
        current = df.iloc[-1]
        prev = df.iloc[-2]
        
        features = []
        
        # Price momentum (normalized)
        returns = (current['close'] - prev['close']) / prev['close']
        features.append(np.clip(returns * 10, -1, 1))
        
        # RSI (normalized 0-1 to -1 to 1)
        rsi = current.get('RSI', 50)
        features.append((rsi - 50) / 50)
        
        # EMA trend
        ema_diff = (current.get('EMA_9', 0) - current.get('EMA_21', 0)) / current['close']
        features.append(np.clip(ema_diff * 100, -1, 1))
        
        # Volume spike
        vol_ratio = current['volume'] / df['volume'].tail(20).mean() if df['volume'].tail(20).mean() > 0 else 1
        features.append(np.clip(vol_ratio - 1, -1, 1))
        
        # ATR (volatility)
        atr = current.get('ATR', 0) / current['close']
        features.append(np.clip(atr * 50, 0, 1))
        
        # MACD
        macd = current.get('MACD', 0)
        features.append(np.clip(macd / current['close'] * 100, -1, 1))
        
        # Bollinger Band position
        bb_upper = current.get('BB_Upper', current['close'])
        bb_lower = current.get('BB_Lower', current['close'])
        bb_pos = (current['close'] - bb_lower) / (bb_upper - bb_lower) if bb_upper != bb_lower else 0.5
        features.append(bb_pos * 2 - 1)  # Convert to -1 to 1
        
        # ADX (trend strength)
        adx = current.get('ADX', 20) / 50
        features.append(np.clip(adx, 0, 1))
        
        # Position indicator
        features.append(1 if position_held else -1)
        
        # Recent performance (last 5 candles)
        recent_returns = (df['close'].iloc[-1] - df['close'].iloc[-5]) / df['close'].iloc[-5]
        features.append(np.clip(recent_returns * 5, -1, 1))
        
        # Pad to state_size
        while len(features) < self.state_size:
            features.append(0)
        
        return np.array(features[:self.state_size])
    
    def choose_action(self, state: np.ndarray) -> int:
        """
        Choose action using epsilon-greedy policy.
        
        Actions:
        0 = HOLD
        1 = BUY
        2 = SELL
        """
        if np.random.random() < self.epsilon:
            # Explore
            return random.randint(0, self.action_size - 1)
        
        # Exploit
        state_key = self._discretize_state(state)
        
        if state_key not in self.q_table:
            return 0  # Default to HOLD
        
        return np.argmax(self.q_table[state_key])
    
    def remember(self, state, action, reward, next_state, done):
        """
        Store experience in replay memory.
        """
        self.memory.append((state, action, reward, next_state, done))
    
    def calculate_reward(self, action: int, pnl_pct: float, held_position: bool) -> float:
        """
        Calculate reward for an action.
        """
        reward = 0
        
        # Core reward from P&L
        reward += pnl_pct * 100  # Scale P&L to meaningful reward
        
        # Penalty for frequent trading (overtrading)
        if action != 0:  # Non-hold actions
            reward -= 0.1
        
        # Bonus for profitable trades
        if action == 2 and pnl_pct > 0:  # Profitable sell
            reward += 5
        
        # Penalty for losses
        if pnl_pct < -0.01:  # More than 1% loss
            reward -= 10
        
        return reward
    
    def learn(self):
        """
        Learn from experiences using Q-learning.
        """
        if len(self.memory) < self.batch_size:
            return
        
        batch = random.sample(self.memory, self.batch_size)
        
        for state, action, reward, next_state, done in batch:
            state_key = self._discretize_state(state)
            next_state_key = self._discretize_state(next_state)
            
            # Initialize Q-values if not exists
            if state_key not in self.q_table:
                self.q_table[state_key] = np.zeros(self.action_size)
            if next_state_key not in self.q_table:
                self.q_table[next_state_key] = np.zeros(self.action_size)
            
            # Q-learning update
            if done:
                target = reward
            else:
                target = reward + self.gamma * np.max(self.q_table[next_state_key])
            
            # Update Q-value
            current_q = self.q_table[state_key][action]
            self.q_table[state_key][action] = current_q + self.learning_rate * (target - current_q)
        
        # Decay exploration
        if self.epsilon > self.epsilon_min:
            self.epsilon *= self.epsilon_decay
    
    def get_trading_decision(self, df, current_position: bool = False) -> dict:
        """
        Get trading decision from RL agent.
        """
        state = self.get_state(df, current_position)
        action = self.choose_action(state)
        
        action_map = {0: 'HOLD', 1: 'BUY', 2: 'SELL'}
        
        return {
            'action': action_map[action],
            'action_id': action,
            'epsilon': self.epsilon,
            'confidence': 1 - self.epsilon,
            'state': state.tolist()
        }
    
    def update_from_trade(self, entry_state, action, exit_state, pnl_pct, done=False):
        """
        Update agent after a trade completes.
        """
        reward = self.calculate_reward(action, pnl_pct, False)
        
        self.remember(entry_state, action, reward, exit_state, done)
        self.learn()
        
        # Track performance
        self.episode_rewards.append(reward)
        self.actions_taken.append(action)
        
        # Auto-save after every trade to ensure persistence
        self._save_model()
    
    def _save_model(self):
        """
        Save Q-table and parameters.
        """
        import os
        os.makedirs('models', exist_ok=True)
        
        data = {
            'q_table': dict(self.q_table),
            'epsilon': self.epsilon,
            'episode_rewards': list(self.episode_rewards)[-1000:],
            'timestamp': datetime.now().isoformat()
        }
        
        with open(self.model_path, 'wb') as f:
            pickle.dump(data, f)
    
    def _load_model(self):
        """
        Load saved model.
        """
        try:
            with open(self.model_path, 'rb') as f:
                data = pickle.load(f)
                self.q_table = {tuple(k) if isinstance(k, list) else k: v 
                               for k, v in data['q_table'].items()}
                self.epsilon = data.get('epsilon', 0.5)
                self.episode_rewards = data.get('episode_rewards', [])
                print(f"[RL] Loaded model with {len(self.q_table)} states")
        except FileNotFoundError:
            print("[RL] No saved model found, starting fresh")
        except Exception as e:
            print(f"[RL] Error loading model: {e}")
    
    def get_performance_stats(self) -> dict:
        """
        Get agent performance statistics.
        """
        if not self.episode_rewards:
            return {'status': 'No data yet'}
        
        recent = self.episode_rewards[-100:]
        
        return {
            'total_episodes': len(self.episode_rewards),
            'avg_reward_recent': np.mean(recent),
            'total_reward': sum(self.episode_rewards),
            'epsilon': self.epsilon,
            'q_table_size': len(self.q_table),
            'learning_progress': 'Exploring' if self.epsilon > 0.5 else 'Exploiting'
        }
