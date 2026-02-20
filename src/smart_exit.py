"""
Smart Exit Timing
Detects momentum exhaustion and optimal exit points beyond simple TP/SL.
"""
import pandas as pd
from datetime import datetime


class SmartExitAnalyzer:
    """
    Analyzes momentum and price action to determine optimal exit timing.
    Don't wait for TP if momentum is dying.
    """
    
    def __init__(self):
        pass
    
    def detect_momentum_exhaustion(self, df: pd.DataFrame) -> dict:
        """
        Detect if upward momentum is exhausting (time to exit).
        
        Signals:
        1. RSI divergence (price up, RSI down)
        2. Volume declining on price rise
        3. Candle body shrinking
        4. Upper wicks getting longer
        
        Returns:
            dict: {
                'exhausted': bool,
                'confidence': float (0-1),
                'signals': list
            }
        """
        if len(df) < 10:
            return {'exhausted': False, 'confidence': 0, 'signals': []}
        
        signals = []
        score = 0
        
        recent = df.tail(5)
        prev = df.tail(10).head(5)
        current = df.iloc[-1]
        
        # 1. RSI Divergence (Bearish)
        if 'RSI' in df.columns:
            current_rsi = current['RSI']
            prev_rsi = prev['RSI'].mean()
            
            price_up = current['close'] > prev['close'].mean()
            rsi_down = current_rsi < prev_rsi
            
            if price_up and rsi_down and current_rsi > 60:
                signals.append("Bearish RSI divergence")
                score += 2
        
        # 2. Volume Declining
        avg_vol_recent = recent['volume'].mean()
        avg_vol_prev = prev['volume'].mean()
        
        if avg_vol_recent < avg_vol_prev * 0.7:
            signals.append("Volume declining")
            score += 1
        
        # 3. Candle Bodies Shrinking
        recent_body = abs(recent['close'] - recent['open']).mean()
        prev_body = abs(prev['close'] - prev['open']).mean()
        
        if recent_body < prev_body * 0.5:
            signals.append("Candle bodies shrinking")
            score += 1
        
        # 4. Long Upper Wicks (Selling Pressure)
        recent_upper_wick = (recent['high'] - recent[['open', 'close']].max(axis=1)).mean()
        recent_body_avg = abs(recent['close'] - recent['open']).mean()
        
        if recent_body_avg > 0 and recent_upper_wick > recent_body_avg * 1.5:
            signals.append("Long upper wicks (selling pressure)")
            score += 1.5
        
        # 5. Near Resistance (if available)
        if 'Near_Resistance' in df.columns and current['Near_Resistance']:
            signals.append("At resistance level")
            score += 1
        
        # Calculate confidence
        max_score = 6.5
        confidence = min(score / max_score, 1.0)
        exhausted = confidence > 0.4
        
        return {
            'exhausted': exhausted,
            'confidence': round(confidence, 2),
            'signals': signals,
            'recommendation': 'EXIT' if exhausted else 'HOLD'
        }
    
    def detect_reversal_signals(self, df: pd.DataFrame) -> dict:
        """
        Detect potential reversal signals that suggest early exit.
        """
        if len(df) < 5:
            return {'reversal_likely': False, 'signals': []}
        
        signals = []
        current = df.iloc[-1]
        prev = df.iloc[-2]
        
        # 1. Bearish Engulfing
        if 'CDL_ENGULFING' in df.columns and current['CDL_ENGULFING'] == -100:
            signals.append("Bearish engulfing pattern")
        
        # 2. Shooting Star / Hanging Man
        body = abs(current['close'] - current['open'])
        upper_wick = current['high'] - max(current['close'], current['open'])
        lower_wick = min(current['close'], current['open']) - current['low']
        
        if body > 0 and upper_wick > body * 2 and lower_wick < body * 0.5:
            if current['close'] < current['open']:  # Red candle
                signals.append("Shooting star / Hanging man")
        
        # 3. Double Top Formation
        if 'Pattern_DoubleTop' in df.columns and current['Pattern_DoubleTop']:
            signals.append("Double top pattern forming")
        
        # 4. Break of Structure (Bearish)
        if 'BOS_Bearish' in df.columns and current['BOS_Bearish']:
            signals.append("Bearish break of structure")
        
        return {
            'reversal_likely': len(signals) >= 2,
            'signals': signals,
            'recommendation': 'EXIT' if len(signals) >= 2 else 'HOLD'
        }
    
    def should_exit_early(self, df: pd.DataFrame, entry_price: float, current_price: float) -> dict:
        """
        Determine if we should exit before hitting TP.
        
        Returns:
            dict: {
                'exit': bool,
                'reason': str,
                'profit_pct': float
            }
        """
        profit_pct = (current_price - entry_price) / entry_price
        
        # If we're at a loss, never suggest early exit
        if profit_pct < 0:
            return {
                'exit': False,
                'reason': 'Position in loss - hold',
                'profit_pct': profit_pct
            }
        
        # Check exhaustion
        exhaustion = self.detect_momentum_exhaustion(df)
        reversal = self.detect_reversal_signals(df)
        
        # Decision matrix
        should_exit = False
        reasons = []
        
        # If in profit and momentum exhausted
        if profit_pct > 0.01 and exhaustion['exhausted']:  # > 1% profit
            should_exit = True
            reasons.extend(exhaustion['signals'])
        
        # If in good profit and reversal signals
        if profit_pct > 0.015 and reversal['reversal_likely']:  # > 1.5% profit
            should_exit = True
            reasons.extend(reversal['signals'])
        
        # If in great profit, take it regardless
        if profit_pct > 0.03 and (exhaustion['confidence'] > 0.3 or reversal['signals']):
            should_exit = True
            reasons.append(f"Taking {profit_pct:.1%} profit before reversal")
        
        return {
            'exit': should_exit,
            'reason': ' | '.join(reasons) if reasons else 'Momentum intact - hold',
            'profit_pct': round(profit_pct * 100, 2),
            'exhaustion': exhaustion,
            'reversal': reversal
        }
    
    def get_exit_score(self, df: pd.DataFrame, entry_price: float, current_price: float) -> dict:
        """
        Get a numerical exit score for position management.
        
        Returns:
            dict: {
                'score': float (0-10, higher = exit more urgently),
                'action': 'HOLD' | 'PARTIAL_EXIT' | 'FULL_EXIT'
            }
        """
        result = self.should_exit_early(df, entry_price, current_price)
        
        score = 0
        
        # Profit factor
        profit_pct = result['profit_pct']
        if profit_pct > 3:
            score += 3
        elif profit_pct > 2:
            score += 2
        elif profit_pct > 1:
            score += 1
        
        # Exhaustion factor
        if result['exhaustion']['exhausted']:
            score += result['exhaustion']['confidence'] * 4
        
        # Reversal factor
        if result['reversal']['reversal_likely']:
            score += 3
        elif result['reversal']['signals']:
            score += len(result['reversal']['signals'])
        
        # Determine action
        if score >= 7:
            action = 'FULL_EXIT'
        elif score >= 4:
            action = 'PARTIAL_EXIT'
        else:
            action = 'HOLD'
        
        return {
            'score': round(score, 1),
            'action': action,
            'profit_pct': profit_pct
        }
