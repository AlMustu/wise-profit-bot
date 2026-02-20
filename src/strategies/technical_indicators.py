import pandas_ta as ta
import pandas as pd
import numpy as np
from scipy.signal import argrelextrema
from sklearn.linear_model import LinearRegression
from datetime import datetime, timezone
from src.config import (
    CANDLE_LIMIT, TIMEFRAME, 
    STRATEGY_SENTIMENT, STRATEGY_MTF_FILTER, STRATEGY_SMC,
    STRATEGY_KILL_ZONES, STRATEGY_PATTERNS, STRATEGY_VOLUME,
    STRATEGY_SNR, STRATEGY_RSI, STRATEGY_DIVERGENCE,
    STRATEGY_HARMONICS, STRATEGY_LINREG, STRATEGY_VOL_PROFILE, 
    STRATEGY_ASTRO, STRATEGY_GLOBAL_24H,
    ASIAN_SESSION_START, ASIAN_SESSION_END
)

class TechnicalIndicators:
    @staticmethod
    def add_divergence(df):
        """
        Detects Hidden Divergence (Trend Continuation).
        Bullish Hidden: Price Higher Low + RSI Lower Low.
        Bearish Hidden: Price Lower High + RSI Higher High.
        """
        df['Hidden_Bullish_Div'] = False
        df['Hidden_Bearish_Div'] = False
        
        window = 5
        if len(df) < window * 4:
            return df
            
        # We look for the last two 'valleys' in RSI and Price
        df['rsi_valley'] = (df['RSI'] == df['RSI'].rolling(window*2+1, center=True).min())
        df['rsi_peak'] = (df['RSI'] == df['RSI'].rolling(window*2+1, center=True).max())
        
        # Bullish Hidden Divergence
        valleys = df[df['rsi_valley']].index
        if len(valleys) >= 2:
            v1, v2 = valleys[-2], valleys[-1]
            # Price Higher Low + RSI Lower Low
            if df['low'][v2] > df['low'][v1] and df['RSI'][v2] < df['RSI'][v1]:
                df.at[v2, 'Hidden_Bullish_Div'] = True
                
        # Bearish Hidden Divergence
        peaks = df[df['rsi_peak']].index
        if len(peaks) >= 2:
            p1, p2 = peaks[-2], peaks[-1]
            # Price Lower High + RSI Higher High
            if df['high'][p2] < df['high'][p1] and df['RSI'][p2] > df['RSI'][p1]:
                df.at[p2, 'Hidden_Bearish_Div'] = True

        return df

    @staticmethod
    def add_all_indicators(df):
        df = TechnicalIndicators.add_emas(df)
        df = TechnicalIndicators.add_rsi(df)
        df = TechnicalIndicators.add_macd(df)
        df = TechnicalIndicators.add_atr(df)
        df = TechnicalIndicators.add_patterns(df)
        df = TechnicalIndicators.add_volume_analysis(df)
        df = TechnicalIndicators.add_divergence(df)
        df = TechnicalIndicators.add_harmonics(df)
        df = TechnicalIndicators.add_linear_regression(df)
        df = TechnicalIndicators.add_volume_profile(df)
        df = TechnicalIndicators.add_zigzag_patterns(df)
        df = TechnicalIndicators.add_chart_patterns(df)
        df = TechnicalIndicators.add_fib_levels(df)
        return df

    @staticmethod
    def add_emas(df):
        # Standard EMAs
        df['EMA_20'] = ta.ema(df['close'], length=20)
        df['EMA_50'] = ta.ema(df['close'], length=50)
        df['EMA_100'] = ta.ema(df['close'], length=100)
        df['EMA_200'] = ta.ema(df['close'], length=200)
        
        # Scalping EMAs (faster)
        df['EMA_9'] = ta.ema(df['close'], length=9)
        df['EMA_21'] = ta.ema(df['close'], length=21)
        
        # ADX for trend strength
        adx = ta.adx(df['high'], df['low'], df['close'], length=14)
        if adx is not None and 'ADX_14' in adx.columns:
            df['ADX'] = adx['ADX_14']
        else:
            df['ADX'] = 20  # Default neutral
        
        # Bollinger Bands for scalping
        bb = ta.bbands(df['close'], length=20, std=2)
        if bb is not None and not bb.empty:
            # Dynamically find columns to avoid version/naming mismatches (e.g. 2.0 vs 2)
            lower_col = next((c for c in bb.columns if c.startswith('BBL')), None)
            mid_col = next((c for c in bb.columns if c.startswith('BBM')), None)
            upper_col = next((c for c in bb.columns if c.startswith('BBU')), None)
            
            if upper_col and lower_col:
                df['BB_Upper'] = bb[upper_col]
                df['BB_Lower'] = bb[lower_col]
                df['BB_Middle'] = bb[mid_col] if mid_col else (df['BB_Upper'] + df['BB_Lower']) / 2
        
        return df

    @staticmethod
    def add_rsi(df):
        df['RSI'] = ta.rsi(df['close'], length=14)
        df['RSI_7'] = ta.rsi(df['close'], length=7)  # Faster RSI for scalping
        return df
    
    @staticmethod
    def add_macd(df):
        macd = ta.macd(df['close'])
        df = pd.concat([df, macd], axis=1)
        return df

    @staticmethod
    def add_atr(df):
        df['ATR'] = ta.atr(df['high'], df['low'], df['close'], length=14)
        return df

    @staticmethod
    def add_patterns(df):
        """
        Adds candlestick patterns: Doji, Engulfing.
        """
        try:
            # 1. Doji
            # dir(ta) confirmed cdl_doji exists at module level
            df['CDL_DOJI'] = ta.cdl_doji(df['open'], df['high'], df['low'], df['close'])
            
            # 2. Engulfing (Manual Implementation)
            # pandas_ta.cdl_engulfing is missing in this environment
            
            # Bullish Engulfing:
            # Prev Candle = Red (Close < Open)
            # Curr Candle = Green (Close > Open)
            # Curr Body engulfs Prev Body (Open <= Prev Close) and (Close >= Prev Open)
            
            curr_green = df['close'] > df['open']
            prev_red = df['close'].shift(1) < df['open'].shift(1)
            engulfs = (df['open'] <= df['close'].shift(1)) & (df['close'] >= df['open'].shift(1))
            
            bullish_eng = curr_green & prev_red & engulfs
            
            # Bearish Engulfing:
            # Prev Candle = Green
            # Curr Candle = Red
            # Curr Body engulfs Prev Body
            
            curr_red = df['close'] < df['open']
            prev_green = df['close'].shift(1) > df['open'].shift(1)
            engulfs_bear = (df['open'] >= df['close'].shift(1)) & (df['close'] <= df['open'].shift(1))
            
            bearish_eng = curr_red & prev_green & engulfs_bear
            
            # Encode: 100 for Bullish, -100 for Bearish, 0 for None
            df['CDL_ENGULFING'] = 0
            df.loc[bullish_eng, 'CDL_ENGULFING'] = 100
            df.loc[bearish_eng, 'CDL_ENGULFING'] = -100
            
            # 3. Inside Bar (Volatility Contraction)
            # Current High < Prev High AND Current Low > Prev Low
            inside = (df['high'] < df['high'].shift(1)) & (df['low'] > df['low'].shift(1))
            df['CDL_INSIDE'] = inside
            
            # 4. Hammer / Shooting Star (Pinbars)
            # Hammer: Small Body, Long Lower Wick, Little/No Upper Wick. Occurs in downtrend.
            # Shooting Star: Small Body, Long Upper Wick. Occurs in uptrend.
            
            body = abs(df['close'] - df['open'])
            upper_wick = df['high'] - df[['close', 'open']].max(axis=1)
            lower_wick = df[['close', 'open']].min(axis=1) - df['low']
            
            # Simple Logic: Wick is 2x Body
            is_hammer = (lower_wick > 2 * body) & (upper_wick < body)
            is_shooting_star = (upper_wick > 2 * body) & (lower_wick < body)
            
            df['CDL_HAMMER'] = is_hammer
            df['CDL_SHOOTING_STAR'] = is_shooting_star
            
        except Exception as e:
            print(f"Error adding patterns: {e}")
            df['CDL_DOJI'] = 0
            df['CDL_ENGULFING'] = 0
            df['CDL_INSIDE'] = False
            df['CDL_HAMMER'] = False
            df['CDL_SHOOTING_STAR'] = False
        
        return df

    @staticmethod
    def add_volume_analysis(df):
        """
        Adds volume analysis.
        """
        # Volume SMA (20) to compare current volume against average
        df['VOL_SMA_20'] = ta.sma(df['volume'], length=20)
        
        # Volume Spike: Current Volume > 2 * Average Volume
        df['VOL_SPIKE'] = df['volume'] > (df['VOL_SMA_20'] * 1.5)
        
        return df

    @staticmethod
    def add_zigzag_patterns(df):
        """
        Identify simple Chart Patterns (Double Top/Bottom) using local peaks (ZigZag-like).
        """
        df['Pattern_DoubleBottom'] = False
        df['Pattern_DoubleTop'] = False
        
        # We need to find local peaks/valleys
        # Window 5 is suitable for 1h candles
        window = 5
        
        # Using the existing swings logic or calculating new ones?
        # Let's calculate simple peaks here for self-containment
        
        df['is_peak'] = df['high'] == df['high'].rolling(window*2+1, center=True).max()
        df['is_valley'] = df['low'] == df['low'].rolling(window*2+1, center=True).min()
        
        # Get indices of last 2 valleys
        valleys = df[df['is_valley']].index
        if len(valleys) >= 2:
            v1 = valleys[-2]
            v2 = valleys[-1]
            
            # Check if they are similar in price (within 1%)
            price_v1 = df['low'][v1]
            price_v2 = df['low'][v2]
            
            if abs(price_v1 - price_v2) / price_v1 < 0.01:
                # Double Bottom Candidate
                df.at[v2, 'Pattern_DoubleBottom'] = True
                
        # Get indices of last 2 peaks
        peaks = df[df['is_peak']].index
        if len(peaks) >= 2:
            p1 = peaks[-2]
            p2 = peaks[-1]
            
            price_p1 = df['high'][p1]
            price_p2 = df['high'][p2]
            
            if abs(price_p1 - price_p2) / price_p1 < 0.01:
                # Double Top Candidate
                df.at[p2, 'Pattern_DoubleTop'] = True

        return df

    @staticmethod
    def check_kill_zone():
        """
        ICT Concept: Kill Zones are high-volatility time windows.
        London: 7-10 AM UTC
        New York: 12-3 PM UTC
        Asian: 0-8 AM UTC
        Silver Bullet: 3-4 AM NY (approx 8-9 AM UTC) and 10-11 AM NY (approx 3-4 PM UTC)
        """
        if STRATEGY_GLOBAL_24H:
            return True, "Global 24/7 Mode Active"

        now_utc = datetime.now(timezone.utc).hour
        
        # Sessions
        if 7 <= now_utc <= 10:
            return True, "London Kill Zone"
        if 12 <= now_utc <= 15:
            return True, "New York Kill Zone"
        if ASIAN_SESSION_START <= now_utc <= ASIAN_SESSION_END:
            return True, "Asian Session (Tokyo/Sydney)"
            
        # ICT Silver Bullet Windows (Approx UTC)
        if now_utc == 8 or now_utc == 15:
            return True, "ICT Silver Bullet Window"

        return False, "Outside Kill Zones"

    @staticmethod
    def check_liquidity_sweeps(df):
        """
        ICT Concept: Detects if price 'swept' a recent high/low before reversing (Stop Hunt).
        """
        lookback = 20
        if len(df) < lookback + 1:
            return False, False

        # Swing Low Sweep (Potential Long)
        # Low of current candle is lower than the lowest low of the last 20 candles
        # BUT closes back above that previous low.
        prev_min_low = df.iloc[-lookback-1:-1]['low'].min()
        current_candle = df.iloc[-1]
        
        sweep_buy = current_candle['low'] < prev_min_low and current_candle['close'] > prev_min_low
        
        # Swing High Sweep (Potential Short)
        prev_max_high = df.iloc[-lookback-1:-1]['high'].max()
        sweep_sell = current_candle['high'] > prev_max_high and current_candle['close'] < prev_max_high
        
        return sweep_buy, sweep_sell

    @staticmethod
    def add_harmonics(df):
        """
        Detects Harmonic Patterns like ABCD.
        """
        df['Harmonic_ABCD_Bullish'] = False
        df['Harmonic_ABCD_Bearish'] = False
        
        if len(df) < 50: return df
        
        # Simple swing detection for Harmonic legs
        # We look for A, B, C, D points
        window = 5
        peaks = argrelextrema(df['high'].values, np.greater, order=window)[0]
        valleys = argrelextrema(df['low'].values, np.less, order=window)[0]
        
        # Combine and sort all pivots
        pivots = []
        for p in peaks: pivots.append((p, 'peak', df['high'].iloc[p]))
        for v in valleys: pivots.append((v, 'valley', df['low'].iloc[v]))
        pivots.sort(key=lambda x: x[0])
        
        if len(pivots) < 4: return df
        
        # ABCD Pattern Check
        # Bullish ABCD: A(peak) -> B(valley) -> C(peak < A) -> D(valley < B)
        # Fibonacci Relations apply (AB = CD roughly)
        last_4 = pivots[-4:]
        p1, p2, p3, p4 = last_4
        
        # Check Bullish ABCD
        if p1[1] == 'peak' and p2[1] == 'valley' and p3[1] == 'peak' and p4[1] == 'valley':
            if p3[2] < p1[2] and p4[2] < p2[2]:
                # Entry at D - Use .at with the actual label (index) for safety
                df.at[df.index[p4[0]], 'Harmonic_ABCD_Bullish'] = True
                
        # Check Bearish ABCD
        if p1[1] == 'valley' and p2[1] == 'peak' and p3[1] == 'valley' and p4[1] == 'peak':
            if p3[2] > p1[2] and p4[2] > p2[2]:
                df.at[df.index[p4[0]], 'Harmonic_ABCD_Bearish'] = True
                
        return df

    @staticmethod
    def add_linear_regression(df):
        """
        Adds Linear Regression Channels.
        """
        lookback = 100
        if len(df) < lookback: return df
        
        x = np.array(range(lookback)).reshape(-1, 1)
        y = df['close'].iloc[-lookback:].values
        
        model = LinearRegression()
        model.fit(x, y)
        
        # Trendline
        y_pred = model.predict(x)
        
        # Std Dev for Channels
        std = np.std(y - y_pred)
        
        df['LinReg_Basis'] = np.nan
        df['LinReg_Upper'] = np.nan
        df['LinReg_Lower'] = np.nan
        
        # Map back to dataframe (only for the window for efficiency)
        df.iloc[-lookback:, df.columns.get_loc('LinReg_Basis')] = y_pred
        df.iloc[-lookback:, df.columns.get_loc('LinReg_Upper')] = y_pred + (std * 2)
        df.iloc[-lookback:, df.columns.get_loc('LinReg_Lower')] = y_pred - (std * 2)
        
        return df

    @staticmethod
    def add_volume_profile(df):
        """
        Calculates POC (Point of Control) from the last N candles.
        """
        lookback = 50
        if len(df) < lookback: return df
        
        data = df.iloc[-lookback:]
        bins = 20
        
        price_range = data['high'].max() - data['low'].min()
        if price_range == 0: return df
        
        bin_size = price_range / bins
        profile = {}
        
        for idx, row in data.iterrows():
            # Distribute volume between High and Low of the candle
            start_bin = int((row['low'] - data['low'].min()) / bin_size)
            end_bin = int((row['high'] - data['low'].min()) / bin_size)
            
            # Simple distribution
            vol_per_bin = row['volume'] / (end_bin - start_bin + 1)
            for b in range(start_bin, min(end_bin + 1, bins)):
                profile[b] = profile.get(b, 0) + vol_per_bin
        
        # Find bin with max volume
        if not profile: return df
        
        poc_bin = max(profile, key=profile.get)
        poc_price = data['low'].min() + (poc_bin * bin_size) + (bin_size / 2)
        
        df['Volume_POC'] = poc_price
        return df

    @staticmethod
    def add_chart_patterns(df):
        """
        Detects Head & Shoulders and Inverse H&S.
        Logic: Left Shoulder (LS), Head (H), Right Shoulder (RS).
        H > LS and H > RS (for Top).
        RS roughly equal to LS.
        """
        df['Pattern_HeadAndShoulders'] = False
        df['Pattern_InvHeadAndShoulders'] = False
        
        if len(df) < 50: return df
        
        # Get Pivots
        window = 5
        peaks = argrelextrema(df['high'].values, np.greater, order=window)[0]
        valleys = argrelextrema(df['low'].values, np.less, order=window)[0]
        
        # Check H&S (Bearish)
        if len(peaks) >= 3:
            ls, h, rs = peaks[-3], peaks[-2], peaks[-1]
            p_ls, p_h, p_rs = df['high'].iloc[ls], df['high'].iloc[h], df['high'].iloc[rs]
            
            # Head must be higher than shoulders
            if p_h > p_ls and p_h > p_rs:
                # Shoulders roughly equal (within 5%)
                if abs(p_ls - p_rs) / p_ls < 0.05:
                    df.at[df.index[rs], 'Pattern_HeadAndShoulders'] = True
                    
        # Check Inverse H&S (Bullish)
        if len(valleys) >= 3:
            ls, h, rs = valleys[-3], valleys[-2], valleys[-1]
            p_ls, p_h, p_rs = df['low'].iloc[ls], df['low'].iloc[h], df['low'].iloc[rs]
            
            # Head must be lower than shoulders
            if p_h < p_ls and p_h < p_rs:
                # Shoulders roughly equal
                if abs(p_ls - p_rs) / p_ls < 0.05:
                    df.at[df.index[rs], 'Pattern_InvHeadAndShoulders'] = True
                    
        return df

    @staticmethod
    def add_fib_levels(df):
        """
        Auto Fibonacci Retracement Levels based on recent Swing High/Low.
        """
        lookback = 100
        if len(df) < lookback: return df
        
        recent = df.iloc[-lookback:]
        max_h = recent['high'].max()
        min_l = recent['low'].min()
        diff = max_h - min_l
        
        # 0, 0.236, 0.382, 0.5, 0.618, 0.786, 1
        current_close = df.iloc[-1]['close']
        
        # Check if we are near a Fib Level (Support/Resistance)
        fib_levels = [0, 0.236, 0.382, 0.5, 0.618, 0.786, 1]
        
        df['Near_Fib_Level'] = False
        
        for level in fib_levels:
            price_level = min_l + (diff * level)
            if abs(current_close - price_level) / current_close < 0.005: # Within 0.5%
                df.at[df.index[-1], 'Near_Fib_Level'] = True
                
        return df

