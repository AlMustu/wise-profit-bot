"""
Sniper Entry System
Calculates optimal entry score based on multiple factors.
Only triggers trades at high-probability price levels.
"""
from typing import Dict, Optional
from datetime import datetime


class SniperEntry:
    """
    Evaluates trade entry quality on a 0-100 scale.
    Requires minimum score of 70 for entry.
    
    Factors:
    - Price at key level (FVG, OB, S/R)
    - RSI in optimal zone
    - Volume confirmation
    - Spread/slippage check
    - Higher TF alignment
    - Kill zone timing
    """
    
    def __init__(self):
        self.min_score = 70  # Minimum score for entry
        
        # Factor weights (must sum to 100)
        self.weights = {
            'key_level': 25,      # Price at FVG/OB/S/R
            'rsi_optimal': 15,    # RSI in sweet spot
            'volume': 15,         # Volume confirmation
            'mtf_align': 20,      # Higher TF alignment
            'spread': 10,         # Low spread
            'kill_zone': 10,      # London/NY session
            'confluence': 5       # Multiple signals
        }
        
        # Kill zone hours (UTC)
        self.kill_zones = {
            'london_open': (8, 10),    # 8-10 UTC
            'ny_open': (13, 15),       # 13-15 UTC
            'overlap': (13, 17),       # London/NY overlap
            'asia': (0, 3)             # Asian session
        }
    
    def calculate_score(self, 
                        df,
                        signal_result: Dict,
                        current_price: float,
                        spread_pct: float = 0.001,
                        is_mtf_aligned: bool = True) -> Dict:
        """
        Calculate sniper entry score.
        
        Args:
            df: OHLCV DataFrame
            signal_result: Result from StrategyEngine.evaluate()
            current_price: Current market price
            spread_pct: Current spread as percentage
            is_mtf_aligned: Whether higher TF confirms
        
        Returns:
            dict with score and breakdown
        """
        scores = {}
        reasons = []
        current = df.iloc[-1]
        
        # ============ KEY LEVEL (25 points) ============
        key_level_score = 0
        
        # Check FVG
        if current.get('FVG_Bullish') or current.get('FVG_Bearish'):
            key_level_score += 12
            reasons.append("Price in FVG zone")
        
        # Check Order Block
        if current.get('In_Bullish_OB') or current.get('In_Bearish_OB'):
            key_level_score += 10
            reasons.append("Price at Order Block")
        
        # Check S/R
        if current.get('Near_Support') or current.get('Near_Resistance'):
            key_level_score += 8
            reasons.append("Near S/R level")
        
        # Check Fibonacci
        if current.get('Near_Fib_Level'):
            key_level_score += 5
            reasons.append("At Fibonacci level")
        
        # Check liquidity sweep
        if 'Sweep' in str(signal_result.get('reason', '')):
            key_level_score += 10
            reasons.append("Liquidity sweep detected")
        
        scores['key_level'] = min(key_level_score, self.weights['key_level'])
        
        # ============ RSI OPTIMAL (15 points) ============
        rsi = current.get('RSI', 50)
        rsi_score = 0
        
        # For BUY: 30-40 is optimal (oversold but not extreme)
        if signal_result.get('signal') == 'BUY':
            if 25 <= rsi <= 35:
                rsi_score = 15
                reasons.append(f"RSI in buy zone ({rsi:.0f})")
            elif 35 < rsi <= 45:
                rsi_score = 10
            elif rsi < 25:
                rsi_score = 8  # Too oversold = risky
            else:
                rsi_score = 3
        
        # For SELL: 60-70 is optimal
        elif signal_result.get('signal') == 'SELL':
            if 65 <= rsi <= 75:
                rsi_score = 15
                reasons.append(f"RSI in sell zone ({rsi:.0f})")
            elif 55 <= rsi < 65:
                rsi_score = 10
            elif rsi > 75:
                rsi_score = 8  # Too overbought
            else:
                rsi_score = 3
        
        scores['rsi_optimal'] = rsi_score
        
        # ============ VOLUME (15 points) ============
        volume_score = 0
        
        # Check volume spike
        if current.get('Volume_Spike'):
            volume_score += 10
            reasons.append("Volume spike confirmed")
        
        # Check OBV trend
        if current.get('OBV_Trend_Up') and signal_result.get('signal') == 'BUY':
            volume_score += 5
        elif current.get('OBV_Trend_Down') and signal_result.get('signal') == 'SELL':
            volume_score += 5
        
        # Basic volume above average
        vol_avg = df['volume'].rolling(20).mean().iloc[-1] if len(df) >= 20 else df['volume'].mean()
        if current.get('volume', 0) > vol_avg * 1.2:
            volume_score += 5
            
        scores['volume'] = min(volume_score, self.weights['volume'])
        
        # ============ MTF ALIGNMENT (20 points) ============
        if is_mtf_aligned:
            scores['mtf_align'] = self.weights['mtf_align']
            reasons.append("Higher TF aligned")
        else:
            scores['mtf_align'] = 0
        
        # ============ SPREAD (10 points) ============
        if spread_pct < 0.0005:  # < 0.05%
            scores['spread'] = 10
            reasons.append("Excellent spread")
        elif spread_pct < 0.001:  # < 0.1%
            scores['spread'] = 8
        elif spread_pct < 0.002:  # < 0.2%
            scores['spread'] = 5
        else:
            scores['spread'] = 2
        
        # ============ KILL ZONE (10 points) ============
        hour = datetime.utcnow().hour
        kill_zone_score = 0
        
        # Check if in optimal trading hours
        if 13 <= hour <= 17:  # London/NY overlap
            kill_zone_score = 10
            reasons.append("London/NY overlap ⚡")
        elif 8 <= hour <= 10:  # London open
            kill_zone_score = 8
            reasons.append("London session")
        elif 13 <= hour <= 15:  # NY open
            kill_zone_score = 8
            reasons.append("NY session")
        elif 0 <= hour <= 3:  # Asia
            kill_zone_score = 5
        else:
            kill_zone_score = 3
        
        scores['kill_zone'] = kill_zone_score
        
        # ============ CONFLUENCE (5 points) ============
        # Based on number of reason categories from strategy engine
        confluence = signal_result.get('debug', {}).get('confluence_bull', 0)
        if signal_result.get('signal') == 'SELL':
            confluence = signal_result.get('debug', {}).get('confluence_bear', 0)
        
        if confluence >= 4:
            scores['confluence'] = 5
            reasons.append(f"High confluence ({confluence} categories)")
        elif confluence >= 3:
            scores['confluence'] = 4
        elif confluence >= 2:
            scores['confluence'] = 3
        else:
            scores['confluence'] = 1
        
        # ============ TOTAL SCORE ============
        total_score = sum(scores.values())
        
        return {
            'score': total_score,
            'min_score': self.min_score,
            'is_sniper': total_score >= self.min_score,
            'breakdown': scores,
            'reasons': reasons,
            'grade': self._get_grade(total_score),
            'recommendation': self._get_recommendation(total_score)
        }
    
    def _get_grade(self, score: int) -> str:
        """Convert score to letter grade."""
        if score >= 90:
            return 'A+'
        elif score >= 80:
            return 'A'
        elif score >= 70:
            return 'B'
        elif score >= 60:
            return 'C'
        elif score >= 50:
            return 'D'
        else:
            return 'F'
    
    def _get_recommendation(self, score: int) -> str:
        """Get trading recommendation based on score."""
        if score >= 85:
            return 'SNIPER ENTRY - Execute immediately'
        elif score >= 70:
            return 'GOOD ENTRY - Proceed with normal size'
        elif score >= 60:
            return 'MARGINAL - Consider reduced size'
        elif score >= 50:
            return 'WEAK - Wait for better setup'
        else:
            return 'SKIP - Low probability entry'
    
    def is_valid_entry(self, score_result: Dict) -> bool:
        """Check if entry meets minimum criteria."""
        return score_result.get('is_sniper', False)
    
    def get_position_multiplier(self, score: int) -> float:
        """
        Get position size multiplier based on entry quality.
        Higher scores = larger positions.
        """
        if score >= 90:
            return 1.5  # 50% larger
        elif score >= 80:
            return 1.25  # 25% larger
        elif score >= 70:
            return 1.0  # Normal
        elif score >= 60:
            return 0.75  # 25% smaller
        else:
            return 0.5  # 50% smaller
