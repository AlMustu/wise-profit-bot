import pandas as pd
import numpy as np

class SmartMoneyConcepts:
    """
    Simplified Smart Money Concepts Analysis.
    Focus on: Break of Structure (BOS), Swing Points, FVG, Support/Resistance, Order Blocks, Fibonacci.
    """
    
    def analyze(self, df):
        df = self.identify_swings(df)
        df = self.identify_bos(df)
        df = self.identify_fvg(df)
        df = self.identify_support_resistance(df)
        df = self.identify_order_blocks(df)
        df = self.identify_fibonacci(df)
        return df

    def identify_swings(self, df, window=5):
        """
        Identify Swing Highs and Swing Lows.
        """
        df['swing_high'] = False
        df['swing_low'] = False
        
        for i in range(window, len(df) - window):
            # Swing High
            if df['high'].iloc[i] == df['high'].iloc[i-window:i+window+1].max():
                df.at[i, 'swing_high'] = True
            
            # Swing Low
            if df['low'].iloc[i] == df['low'].iloc[i-window:i+window+1].min():
                df.at[i, 'swing_low'] = True
                
        return df

    def identify_bos(self, df):
        """
        Identify Break of Structure based on recent swing points.
        """
        df['BOS_Bullish'] = False
        df['BOS_Bearish'] = False
        
        last_swing_high = None
        last_swing_low = None
        
        for i in range(len(df)):
            if df['swing_high'].iloc[i]:
                last_swing_high = df['high'].iloc[i]
            if df['swing_low'].iloc[i]:
                last_swing_low = df['low'].iloc[i]
            
            # Bullish BOS: Close above last swing high
            if last_swing_high and df['close'].iloc[i] > last_swing_high:
                # Basic check to avoid continuous BOS signal
                # Real implementation needs state management
                df.at[i, 'BOS_Bullish'] = True
                
            # Bearish BOS: Close below last swing low
            if last_swing_low and df['close'].iloc[i] < last_swing_low:
                df.at[i, 'BOS_Bearish'] = True
                
        return df

    def identify_fvg(self, df):
        """
        Identify Fair Value Gaps (FVG).
        """
        df['FVG_Bullish'] = False
        df['FVG_Bearish'] = False
        
        # We need at least 3 candles to detect FVG
        for i in range(2, len(df)):
            # Bullish FVG: Low of current candle (i) > High of candle i-2
            # And the middle candle (i-1) is usually a large bullish candle, but strictly the gap matters.
            if df['low'].iloc[i] > df['high'].iloc[i-2]:
                 df.at[i, 'FVG_Bullish'] = True
            
            # Bearish FVG: High of current candle (i) < Low of candle i-2
            if df['high'].iloc[i] < df['low'].iloc[i-2]:
                 df.at[i, 'FVG_Bearish'] = True
                 
        return df

    def identify_support_resistance(self, df):
        """
        Identify key Support and Resistance levels from recent Swing Highs/Lows.
        """
        df['Near_Support'] = False
        df['Near_Resistance'] = False
        
        recent_data = df.tail(50)
        supports = recent_data[recent_data['swing_low']]['low'].values
        resistances = recent_data[recent_data['swing_high']]['high'].values
        
        current_close = df['close'].iloc[-1]
        threshold = current_close * 0.01 # 1% proximity threshold
        
        # Check if current price is near any support
        for sup in supports:
            if abs(current_close - sup) <= threshold:
                df.at[df.index[-1], 'Near_Support'] = True
                break
                
        # Check if current price is near any resistance
        for res in resistances:
            if abs(current_close - res) <= threshold:
                df.at[df.index[-1], 'Near_Resistance'] = True
                break
                
        return df

    def identify_order_blocks(self, df):
        """
        Identify Order Blocks (OB).
        Bullish OB: Last bearish candle before a strong bullish move (Displacement).
        """
        df['OB_Bullish'] = False
        df['OB_Bearish'] = False
        
        # Calculate displacement (Large move relative to past)
        df['body_size'] = abs(df['close'] - df['open'])
        df['avg_body'] = df['body_size'].rolling(20).mean()
        
        for i in range(1, len(df)):
            curr_body = df['body_size'].iloc[i]
            avg_body = df['avg_body'].iloc[i]
            if pd.isna(avg_body): continue

            # Bullish Displacement (Aggressive buying)
            if df['close'].iloc[i] > df['open'].iloc[i] and curr_body > 1.8 * avg_body:
                # Find the last bearish candle before this move
                # We check the candle immediately before (i-1)
                if df['close'].iloc[i-1] < df['open'].iloc[i-1]:
                    df.at[i-1, 'OB_Bullish'] = True

            # Bearish Displacement (Aggressive selling)
            if df['close'].iloc[i] < df['open'].iloc[i] and curr_body > 1.8 * avg_body:
                if df['close'].iloc[i-1] > df['open'].iloc[i-1]:
                    df.at[i-1, 'OB_Bearish'] = True
                     
        return df

    def identify_fibonacci(self, df):
        """
        Identify if price is in a Fibonacci Golden Pocket (0.5 - 0.618) of the recent swing.
        """
        df['Fib_Golden_Pocket'] = False
        
        recent = df.tail(50)
        last_low_idx = recent[recent['swing_low']].last_valid_index()
        last_high_idx = recent[recent['swing_high']].last_valid_index()
        
        if last_low_idx is None or last_high_idx is None:
            return df
            
        low_price = df['low'][last_low_idx]
        high_price = df['high'][last_high_idx]
        current_price = df['close'].iloc[-1]
        
        if last_low_idx < last_high_idx: 
            # Trend UP (Low -> High), Looking for Pullback DOWN
            diff = high_price - low_price
            fib_0_5 = high_price - (0.5 * diff)
            fib_0_618 = high_price - (0.618 * diff)
            if fib_0_618 <= current_price <= fib_0_5:
                df.at[df.index[-1], 'Fib_Golden_Pocket'] = True
                
        elif last_high_idx < last_low_idx:
            # Trend DOWN (High -> Low), Looking for Pullback UP
            diff = high_price - low_price
            fib_0_5 = low_price + (0.5 * diff)
            fib_0_618 = low_price + (0.618 * diff)
            if fib_0_5 <= current_price <= fib_0_618:
                 df.at[df.index[-1], 'Fib_Golden_Pocket'] = True

        return df
