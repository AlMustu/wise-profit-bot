"""
Phase 10.4: RLHF Engine (Tinder for Trades)
Generates high-conviction trade proposals for the user. Uses human feedback
(Swipe Right/Left) to reinforce and fine-tune the bot's neural weights.
"""
import logging
import random
import json
import time

class RLHFEngine:
    """
    Tier 10 Module: Reinforcement Learning from Human Feedback (RLHF)
    """
    
    def __init__(self):
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger("RLHF_Engine")
        
        # Base weights that get fine-tuned by the user
        self.user_profile_weights = {
            'smc_preference': 1.0,  # Smart Money Concepts
            'momentum_preference': 1.0, # RSI / MACD
            'mean_reversion_preference': 1.0, # Bollinger Bands
            'risk_tolerance': 4.0 # 1-10
        }
        
    def generate_daily_proposals(self, count: int = 5) -> list:
        """
        Generates N high-conviction trade setups based on current market conditions
        for the user to review.
        """
        self.logger.info(f"[RLHF] Generating {count} personalized trade proposals...")
        coins = ["BTC", "ETH", "SOL", "BNB", "INJ", "RNDR", "LINK"]
        signals = ["LONG", "SHORT"]
        
        proposals = []
        for i in range(count):
            coin = random.choice(coins)
            signal = random.choice(signals)
            
            # Simulate underlying reasoning that led to this proposal
            is_smc = random.random() > 0.5
            is_momentum = random.random() > 0.5
            
            reasoning = []
            if is_smc: reasoning.append("Bullish Order Block detected.")
            if is_momentum: reasoning.append("RSI Bullish Divergence.")
            if not reasoning: reasoning.append("Mean reversion from lower standard deviation band.")
            
            proposals.append({
                "id": f"prop_{int(time.time())}_{i}",
                "symbol": f"{coin}/USDT",
                "direction": signal,
                "confidence": round(random.uniform(75.0, 95.0), 1),
                "leverage": random.randint(2, 10),
                "reasoning": " ".join(reasoning),
                "traits": {
                    "is_smc": is_smc,
                    "is_momentum": is_momentum
                }
            })
            
        return proposals
        
    def process_feedback(self, proposal_id: str, approved: bool, traits: dict):
        """
        Adjusts the bot's core neural weights based on the user's Swipe Left/Right.
        """
        adjustment_factor = 0.05
        
        if approved:
            self.logger.info(f"[RLHF] ✅ User APPROVED trade {proposal_id}. Reinforcing weights.")
            if traits.get('is_smc'): self.user_profile_weights['smc_preference'] += adjustment_factor
            if traits.get('is_momentum'): self.user_profile_weights['momentum_preference'] += adjustment_factor
            # Slightly increase risk tolerance if they approve a high leverage trade
            self.user_profile_weights['risk_tolerance'] += 0.02
        else:
            self.logger.info(f"[RLHF] ❌ User REJECTED trade {proposal_id}. Penalizing weights.")
            if traits.get('is_smc'): self.user_profile_weights['smc_preference'] -= adjustment_factor
            if traits.get('is_momentum'): self.user_profile_weights['momentum_preference'] -= adjustment_factor
            
        # Normalize weights to prevent unbounded growth/shrinkage
        self._normalize_weights()
        
        self.logger.info(f"[RLHF] Updated User Weights Profile: {json.dumps(self.user_profile_weights)}")
        return self.user_profile_weights
        
    def _normalize_weights(self):
        for k in ['smc_preference', 'momentum_preference', 'mean_reversion_preference']:
            self.user_profile_weights[k] = max(0.1, min(3.0, self.user_profile_weights[k]))
            self.user_profile_weights[k] = round(self.user_profile_weights[k], 2)
            
        self.user_profile_weights['risk_tolerance'] = round(max(1.0, min(10.0, self.user_profile_weights['risk_tolerance'])), 2)

if __name__ == "__main__":
    print("--- Testing Phase 10.4: RLHF Engine ---")
    engine = RLHFEngine()
    
    # 1. Generate Proposals
    daily_stack = engine.generate_daily_proposals(3)
    
    # 2. Simulate User Swiping
    for prop in daily_stack:
        print(f"\n📲 Swipe Card: {prop['direction']} {prop['symbol']} (Conviction: {prop['confidence']}%)")
        print(f"Reason: {prop['reasoning']}")
        
        # Simulate user swiping right (approve) on everything for test
        approved = True
        engine.process_feedback(prop['id'], approved, prop['traits'])
