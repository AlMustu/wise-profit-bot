"""
Bayesian Inference Engine
Update probabilities of market direction using Bayes' theorem.
Combines multiple signals into a unified probability estimate.
"""
import numpy as np
from typing import Dict, List, Optional
from datetime import datetime, timedelta


class BayesianInference:
    """
    Updates belief about market direction (Bullish probability) based on incoming signals.
    Uses Bayesian updating to combine multiple sources of evidence.
    """
    
    def __init__(self, prior_bullish_prob: float = 0.5):
        self.prob_bullish = prior_bullish_prob
        self.prior = prior_bullish_prob
        self.signal_history: List[dict] = []
        self.max_history = 100
        
        # Likelihood parameters for different signal types
        self.signal_likelihoods = {
            'BUY': {'p_given_bull': 0.75, 'p_given_bear': 0.25},
            'SELL': {'p_given_bull': 0.25, 'p_given_bear': 0.75},
            'NEUTRAL': {'p_given_bull': 0.50, 'p_given_bear': 0.50}
        }
        
        # Source credibility weights
        self.source_weights = {
            'technical': 1.0,
            'sentiment': 0.8,
            'macro': 0.7,
            'astro': 0.3,
            'ml': 1.2,
            'whale': 0.9
        }
    
    def update_belief(self, signal: str, confidence: float = 0.5, source: str = 'technical'):
        """
        Bayes Theorem update.
        P(Bull|Signal) = P(Signal|Bull) * P(Bull) / P(Signal)
        
        Args:
            signal: 'BUY', 'SELL', or 'NEUTRAL'
            confidence: Signal confidence (0.0 to 1.0)
            source: Signal source type for weighting
        """
        signal = signal.upper()
        if signal not in self.signal_likelihoods:
            return
        
        # Get base likelihoods
        base_likelihoods = self.signal_likelihoods[signal]
        
        # Adjust likelihoods based on confidence
        # Higher confidence = more extreme likelihoods
        confidence = max(0, min(1, confidence))
        spread = confidence * 0.3  # Max 30% adjustment
        
        if signal == 'BUY':
            p_signal_given_bull = min(0.95, base_likelihoods['p_given_bull'] + spread)
            p_signal_given_bear = max(0.05, base_likelihoods['p_given_bear'] - spread)
        elif signal == 'SELL':
            p_signal_given_bull = max(0.05, base_likelihoods['p_given_bull'] - spread)
            p_signal_given_bear = min(0.95, base_likelihoods['p_given_bear'] + spread)
        else:
            p_signal_given_bull = base_likelihoods['p_given_bull']
            p_signal_given_bear = base_likelihoods['p_given_bear']
        
        # Apply source weight
        weight = self.source_weights.get(source, 1.0)
        
        # Weighted likelihood (move towards 0.5 for lower weights)
        p_signal_given_bull = 0.5 + weight * (p_signal_given_bull - 0.5)
        p_signal_given_bear = 0.5 + weight * (p_signal_given_bear - 0.5)
        
        prior = self.prob_bullish
        
        # Law of total probability for P(Signal)
        p_signal = (p_signal_given_bull * prior) + (p_signal_given_bear * (1 - prior))
        
        # Posterior (Bayes' theorem)
        if p_signal > 0:
            self.prob_bullish = (p_signal_given_bull * prior) / p_signal
        
        # Clamp to avoid extreme probabilities
        self.prob_bullish = max(0.05, min(0.95, self.prob_bullish))
        
        # Log signal
        self.signal_history.append({
            'timestamp': datetime.now().isoformat(),
            'signal': signal,
            'confidence': confidence,
            'source': source,
            'prior': prior,
            'posterior': self.prob_bullish
        })
        
        # Trim history
        if len(self.signal_history) > self.max_history:
            self.signal_history = self.signal_history[-self.max_history:]
    
    def update_from_multiple(self, signals: List[Dict]):
        """
        Update from multiple signals at once.
        
        Args:
            signals: List of dicts with 'signal', 'confidence', 'source' keys
        """
        for sig in signals:
            self.update_belief(
                signal=sig.get('signal', 'NEUTRAL'),
                confidence=sig.get('confidence', 0.5),
                source=sig.get('source', 'technical')
            )
    
    def decay_towards_prior(self, decay_rate: float = 0.1):
        """
        Gradually decay probability back towards prior.
        Call this periodically to prevent staleness.
        """
        self.prob_bullish = self.prob_bullish + decay_rate * (self.prior - self.prob_bullish)
    
    def reset(self):
        """Reset to prior probability."""
        self.prob_bullish = self.prior
        self.signal_history.clear()
    
    def get_probabilities(self) -> dict:
        """Get current probability estimates."""
        return {
            'prob_bullish': round(self.prob_bullish, 4),
            'prob_bearish': round(1 - self.prob_bullish, 4),
            'sentiment': self._get_sentiment(),
            'confidence': self._get_confidence(),
            'signals_processed': len(self.signal_history)
        }
    
    def _get_sentiment(self) -> str:
        """Classify sentiment based on probability."""
        if self.prob_bullish > 0.65:
            return 'STRONG_BULLISH'
        elif self.prob_bullish > 0.55:
            return 'BULLISH'
        elif self.prob_bullish < 0.35:
            return 'STRONG_BEARISH'
        elif self.prob_bullish < 0.45:
            return 'BEARISH'
        else:
            return 'NEUTRAL'
    
    def _get_confidence(self) -> float:
        """
        Calculate confidence in current estimate.
        Higher when probability is further from 0.5.
        """
        distance_from_neutral = abs(self.prob_bullish - 0.5)
        return round(distance_from_neutral * 2, 4)  # 0 to 1 scale
    
    def get_trade_recommendation(self) -> dict:
        """
        Get trading recommendation based on Bayesian analysis.
        """
        probs = self.get_probabilities()
        
        if probs['sentiment'] in ['STRONG_BULLISH', 'BULLISH'] and probs['confidence'] > 0.3:
            action = 'BUY'
            strength = 'STRONG' if probs['sentiment'] == 'STRONG_BULLISH' else 'MODERATE'
        elif probs['sentiment'] in ['STRONG_BEARISH', 'BEARISH'] and probs['confidence'] > 0.3:
            action = 'SELL'
            strength = 'STRONG' if probs['sentiment'] == 'STRONG_BEARISH' else 'MODERATE'
        else:
            action = 'HOLD'
            strength = 'WEAK'
        
        return {
            'action': action,
            'strength': strength,
            'confidence': probs['confidence'],
            'bullish_prob': probs['prob_bullish'],
            'bearish_prob': probs['prob_bearish']
        }
    
    def get_signal_summary(self) -> dict:
        """Get summary of recent signals."""
        if not self.signal_history:
            return {'buy_count': 0, 'sell_count': 0, 'neutral_count': 0}
        
        recent = self.signal_history[-20:]  # Last 20 signals
        
        return {
            'buy_count': sum(1 for s in recent if s['signal'] == 'BUY'),
            'sell_count': sum(1 for s in recent if s['signal'] == 'SELL'),
            'neutral_count': sum(1 for s in recent if s['signal'] == 'NEUTRAL'),
            'avg_confidence': np.mean([s['confidence'] for s in recent]) if recent else 0,
            'last_update': recent[-1]['timestamp'] if recent else None
        }


class MultiBayesianEngine:
    """
    Manages multiple Bayesian inference engines for different symbols.
    """
    
    def __init__(self):
        self.engines: Dict[str, BayesianInference] = {}
        self.global_engine = BayesianInference()  # Market-wide sentiment
    
    def get_engine(self, symbol: str) -> BayesianInference:
        """Get or create engine for symbol."""
        if symbol not in self.engines:
            self.engines[symbol] = BayesianInference()
        return self.engines[symbol]
    
    def update_symbol(self, symbol: str, signal: str, confidence: float = 0.5, source: str = 'technical'):
        """Update belief for a specific symbol."""
        engine = self.get_engine(symbol)
        engine.update_belief(signal, confidence, source)
        
        # Also update global engine
        self.global_engine.update_belief(signal, confidence * 0.5, source)  # Reduced weight for global
    
    def get_all_probabilities(self) -> dict:
        """Get probabilities for all tracked symbols."""
        return {
            'global': self.global_engine.get_probabilities(),
            'symbols': {
                symbol: engine.get_probabilities()
                for symbol, engine in self.engines.items()
            }
        }
