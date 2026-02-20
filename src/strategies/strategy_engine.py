"""
Strategy Engine
Core logic for evaluating market signals. Shared between Live Bot and Backtester.
"""
from src.config import (STRATEGY_MTF_FILTER, STRATEGY_KILL_ZONES, STRATEGY_SMC, 
                        STRATEGY_PATTERNS, STRATEGY_VOLUME, STRATEGY_SNR, 
                        STRATEGY_RSI, STRATEGY_SENTIMENT, STRATEGY_DIVERGENCE,
                        STRATEGY_HARMONICS, STRATEGY_LINREG, STRATEGY_VOL_PROFILE,
                        STRATEGY_ASTRO,
                        WEIGHT_EMA, WEIGHT_RSI_LEVEL, WEIGHT_HIDDEN_DIV,
                        WEIGHT_SMC_BOS, WEIGHT_SMC_FVG, WEIGHT_SMC_OB,
                        WEIGHT_PATTERN_CDL, WEIGHT_PATTERN_CHART, WEIGHT_SNR,
                        WEIGHT_LIQUIDITY_SWEEP, WEIGHT_HARMONIC, WEIGHT_LINREG,
                        WEIGHT_VOL_POC, WEIGHT_ASTRO)

# Define local constant if not in config yet (or add to config)
WEIGHT_INSTITUTIONAL = 2.0
WEIGHT_WHALE = 1.5
WEIGHT_FEAR_GREED = 1.0
WEIGHT_CORRELATION = 1.0

# Import AI & Exotic Components
try:
    from src.strategies.astro_logic import AstroLogic
except ImportError:
    AstroLogic = None

try:
    from src.ml_scorer import MLSignalScorer
except ImportError:
    MLSignalScorer = None

try:
    from src.whale_tracker import WhaleTracker
except ImportError:
    WhaleTracker = None

try:
    from src.correlation_analyzer import CorrelationAnalyzer
except ImportError:
    CorrelationAnalyzer = None

try:
    from src.fear_greed_trader import FearGreedTrader
except ImportError:
    FearGreedTrader = None

try:
    from src.liquidation_analyzer import LiquidationAnalyzer
except ImportError:
    LiquidationAnalyzer = None

try:
    from src.funding_analyzer import FundingAnalyzer
except ImportError:
    FundingAnalyzer = None

# User Strategy Plugin Support
import os
import importlib.util
from src.strategies.base_strategy import BaseStrategy
from src.sniper_entry import SniperEntry

class StrategyEngine:
    def __init__(self, settings_manager=None, exchange_manager=None):
        self.settings = settings_manager
        self.exchange = exchange_manager
        
        # Initialize AI Components
        self.ml_scorer = MLSignalScorer() if MLSignalScorer else None
        self.liquidation_analyzer = LiquidationAnalyzer() if LiquidationAnalyzer else None
        self.funding_analyzer = FundingAnalyzer() if FundingAnalyzer else None
        self.astro = AstroLogic() if AstroLogic else None
        self.sniper = SniperEntry()
        
        # Intelligence Integrations (previously unused)
        self.whale_tracker = WhaleTracker() if WhaleTracker else None
        self.correlation_analyzer = CorrelationAnalyzer(self.exchange) if CorrelationAnalyzer and self.exchange else None
        self.fear_greed_trader = FearGreedTrader() if FearGreedTrader else None
        
        # Load User Strategies (Plugins)
        self.user_strategies = []
        self._load_user_strategies()
        
    def _load_user_strategies(self):
        """
        Dynamically load all user-defined strategies from user_strategies/ folder.
        """
        user_strategies_dir = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 
            'user_strategies'
        )
        
        if not os.path.exists(user_strategies_dir):
            print("[STRATEGY] No user_strategies/ folder found. Skipping plugins.")
            return
        
        for filename in os.listdir(user_strategies_dir):
            if filename.endswith('.py') and not filename.startswith('_'):
                filepath = os.path.join(user_strategies_dir, filename)
                module_name = filename[:-3]  # Remove .py
                
                try:
                    # Dynamic import
                    spec = importlib.util.spec_from_file_location(module_name, filepath)
                    module = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(module)
                    
                    # Find classes that inherit from BaseStrategy
                    for attr_name in dir(module):
                        attr = getattr(module, attr_name)
                        if (isinstance(attr, type) and 
                            issubclass(attr, BaseStrategy) and 
                            attr is not BaseStrategy):
                            # Instantiate and add
                            strategy_instance = attr()
                            self.user_strategies.append(strategy_instance)
                            print(f"[STRATEGY] Loaded plugin: {strategy_instance.name} v{strategy_instance.version}")
                except Exception as e:
                    print(f"[STRATEGY] Failed to load {filename}: {e}")
        
    def _get_setting(self, key, default):
        """Helper to get setting from manager or fallback to default."""
        if self.settings:
            # Try to get from settings manager (handles type casting if implemented, or we cast here)
            # Assuming settings.get returns string from env, we need to cast bools
            val = self.settings.get(key)
            if val is not None:
                if isinstance(default, bool):
                    return str(val).lower() in ('true', '1', 'yes')
                return type(default)(val)
                return type(default)(val)
        return default

    def detect_regime(self, df, feature_flags=None):
        """
        AI-Based Regime Detection.
        Fix 33: Hybrid HMM + basic regime for more accurate classification.
        """
        try:
            current = df.iloc[-1]
            close = df['close']
            
            # Volatility (Std Dev of Returns)
            returns = close.pct_change()
            volatility = returns.std()
            
            # Trend Strength (SMA Slope & Distance)
            sma_50 = current.get('EMA_50', close.mean())
            trend_strength = (current['close'] - sma_50) / sma_50 if sma_50 > 0 else 0
            
            # ADX
            adx = current.get('ADX', 20)
            
            # Basic Classification
            basic_regime = 'RANGING'
            if volatility > 0.03:
                basic_regime = 'VOLATILE'
            elif adx < 20:
                basic_regime = 'RANGING'
            elif trend_strength > 0.02:
                basic_regime = 'BULLISH'
            elif trend_strength < -0.02:
                basic_regime = 'BEARISH'
            
            # ============ FIX 33: HYBRID HMM REGIME ============
            # Blend with quant regime data if available (60% HMM, 40% basic)
            if feature_flags:
                hmm_regime = feature_flags.get('regime_data', {}).get('regime', '')
                if hmm_regime in ('BULLISH', 'BEARISH', 'RANGING', 'VOLATILE'):
                    # If HMM and basic agree, high confidence
                    if hmm_regime == basic_regime:
                        return basic_regime
                    # HMM wins on trend detection, basic wins on volatility
                    if basic_regime == 'VOLATILE':
                        return 'VOLATILE'  # Volatility is objective
                    return hmm_regime  # Trust HMM for trend/range
            
            return basic_regime
            
        except:
            return 'RANGING'

    def get_strategy_weights(self, regime, strategy_mode=None):
        """
        Returns dynamic weights based on Market Regime and Active Strategy Mode.
        """
        # Default Weights
        weights = {
            'TREND': 1.0,   # EMA, MACD
            'BREAKOUT': 1.0, # BOS, Volume
            'REVERSAL': 1.0, # RSI, Divergence, Sweep
            'RANGING': 1.0  # Bollinger, SNR
        }
        
        # 1. Regime Base Weights
        if regime == 'BULLISH':
            weights.update({'TREND': 2.0, 'BREAKOUT': 1.5, 'REVERSAL': 0.5, 'RANGING': 0.2})
        elif regime == 'BEARISH':
            weights.update({'TREND': 2.0, 'BREAKOUT': 1.5, 'REVERSAL': 0.5, 'RANGING': 0.2})
        elif regime == 'RANGING':
            weights.update({'TREND': 0.2, 'BREAKOUT': 0.5, 'REVERSAL': 2.5, 'RANGING': 2.5})
        elif regime == 'VOLATILE':
            weights.update({'TREND': 1.5, 'BREAKOUT': 0.5, 'REVERSAL': 0.5, 'RANGING': 0.5})
            
        # 2. Strategy Mode Override (from Rotator)
        if strategy_mode:
            boost = 2.0
            if strategy_mode == 'scalping':
                weights['BREAKOUT'] *= boost
                weights['RANGING'] *= boost
            elif strategy_mode == 'swing':
                weights['TREND'] *= boost
                weights['REVERSAL'] *= boost
            elif strategy_mode == 'trend_following':
                weights['TREND'] *= boost * 1.5
            elif strategy_mode == 'mean_reversion':
                weights['REVERSAL'] *= boost
                weights['RANGING'] *= boost
                
        return weights

    def evaluate(self, df, trend_bullish_4h, trend_bearish_4h, sentiment_score=0, sweep_buy=False, sweep_sell=False, feature_flags=None, strategy_mode=None):
        """
        Logic combining multiple confirmations.
        """
        if feature_flags is None:
            feature_flags = {}
            
        # Helper to check feature flag safely (From arguments OR dynamic settings)
        def is_enabled(key):
            # 1. Check override arg
            if key in feature_flags: return feature_flags[key]
            # 2. Check dynamic settings (e.g. STRATEGY_SMC)
            return self._get_setting(f"STRATEGY_{key}", True)

        current = df.iloc[-1]
        
        # -- COMMERCIAL GATING / FEATURE FLAGS --
        # Now using dynamic lookup
        s_smc = is_enabled('SMC')
        s_harmonics = is_enabled('HARMONICS')
        s_astro = is_enabled('ASTRO')
        s_linreg = is_enabled('LINREG')
        s_vol = is_enabled('VOL_PROFILE')
        s_divergence = is_enabled('DIVERGENCE')
        s_patterns = is_enabled('PATTERNS')
        s_volume = is_enabled('VOLUME')
        s_snr = is_enabled('SNR')
        s_sentiment = is_enabled('SENTIMENT')
        
        # -- 1. AI REGIME DETECTION (Fix 33: with HMM hybrid) --
        # -- 1. AI REGIME DETECTION (Fix 33: with HMM hybrid) --
        regime = self.detect_regime(df, feature_flags)
             
        # 1. Dynamic Weights (with Rotator Override)
        W = self.get_strategy_weights(regime, strategy_mode=strategy_mode)
        
        score_bullish = 0
        reasons_bullish = []
        score_bearish = 0
        reasons_bearish = []
        
        # -- 2. ASTROLOGY LAYER --
        if s_astro and AstroLogic:
            moon_phase = AstroLogic.get_lunar_phase()
            is_retrograde = AstroLogic.is_mercury_retrograde()
            
            if moon_phase == "New Moon":
                score_bullish += WEIGHT_ASTRO
                reasons_bullish.append("New Moon (Bullish Energy)")
            elif moon_phase == "Full Moon":
                score_bearish += WEIGHT_ASTRO
                reasons_bearish.append("Full Moon (Bearish Energy)")
                
            if is_retrograde:
                reasons_bullish.append("Mercury Retrograde (Caution)")
                reasons_bearish.append("Mercury Retrograde (Caution)")

        # -- 0. Multi-Timeframe Trend Filter (Use TREND Weight) --
        mtf_aligned = True # Default True if disabled
        
        # Read MTF filter setting from runtime settings (syncs with frontend)
        from src.runtime_settings import get_setting
        mtf_filter_enabled = get_setting('strategy_mtf_filter', STRATEGY_MTF_FILTER)
        
        if mtf_filter_enabled:
            # We only look for LONGS if 4h is Bullish
            mtf_aligned = False 
            if trend_bullish_4h:
                score_bullish += 1 * W['TREND']
                reasons_bullish.append("4H Trend Bullish")
                mtf_aligned = True # Potential Long
            if trend_bearish_4h:
                score_bearish += 1 * W['TREND']
                reasons_bearish.append("4H Trend Bearish")
                if not trend_bullish_4h: mtf_aligned = True # Potential Short (logic is symmetric check later)


        # -- 1. EMA Trend Filter (1h) --
        ema_bullish = current.get('EMA_20', 0) > current.get('EMA_50', 0)
        ema_bearish = current.get('EMA_20', 0) < current.get('EMA_50', 0)
        
        if ema_bullish:
             score_bullish += WEIGHT_EMA * W['TREND']
             reasons_bullish.append("1H EMA Bullish")
        elif ema_bearish:
             score_bearish += WEIGHT_EMA * W['TREND']
             reasons_bearish.append("1H EMA Bearish")
             
        # -- 1b. RANGING STRATEGY: Bollinger Bands --
        if regime == 'RANGING':
             if 'BB_Lower' in current and current['close'] <= current['BB_Lower']:
                 score_bullish += 2.0 * W['RANGING']
                 reasons_bullish.append("Bollinger Lower Band Bounce")
             elif 'BB_Upper' in current and current['close'] >= current['BB_Upper']:
                 score_bearish += 2.0 * W['RANGING']
                 reasons_bearish.append("Bollinger Upper Band Rejection")

        # -- 2. RSI (Momentum & Divergence) -- FIX 32: Corrected thresholds
        if STRATEGY_RSI and 'RSI' in current:
            if current['RSI'] < 20:  # Deep oversold = extra boost
                score_bullish += WEIGHT_RSI_LEVEL * 1.5 * W['REVERSAL']
                reasons_bullish.append(f"RSI Deep Oversold ({current['RSI']:.0f})")
            elif current['RSI'] < 30:  # Standard oversold (was 33)
                score_bullish += WEIGHT_RSI_LEVEL * W['REVERSAL']
                reasons_bullish.append("RSI Oversold")
            elif current['RSI'] > 80:  # Deep overbought = extra boost
                score_bearish += WEIGHT_RSI_LEVEL * 1.5 * W['REVERSAL']
                reasons_bearish.append(f"RSI Deep Overbought ({current['RSI']:.0f})")
            elif current['RSI'] > 70:  # Standard overbought (was 67)
                score_bearish += WEIGHT_RSI_LEVEL * W['REVERSAL']
                reasons_bearish.append("RSI Overbought")

        if s_divergence:
            if current.get('Hidden_Bullish_Div'):
                score_bullish += WEIGHT_HIDDEN_DIV
                reasons_bullish.append("RSI Hidden Bullish Divergence")
            if current.get('Hidden_Bearish_Div'):
                score_bearish += WEIGHT_HIDDEN_DIV
                reasons_bearish.append("RSI Hidden Bearish Divergence")

        # -- 3. Smart Money (BOS / FVG / OB / Fib / Sweep) --
        if s_smc:
            # BOS
            if current.get('BOS_Bullish'):
                score_bullish += WEIGHT_SMC_BOS
                reasons_bullish.append("Bullish BOS")
            if current.get('BOS_Bearish'):
                score_bearish += WEIGHT_SMC_BOS
                reasons_bearish.append("Bearish BOS")
                
            # FVG
            if current.get('FVG_Bullish'):
                score_bullish += WEIGHT_SMC_FVG
                reasons_bullish.append("Bullish FVG")
            if current.get('FVG_Bearish'):
                score_bearish += WEIGHT_SMC_FVG
                reasons_bearish.append("Bearish FVG")

            # Liquidity Sweeps
            if sweep_buy:
                score_bullish += WEIGHT_LIQUIDITY_SWEEP
                reasons_bullish.append("ICT Liquidity Sweep (Buy)")
            if sweep_sell:
                score_bearish += WEIGHT_LIQUIDITY_SWEEP
                reasons_bearish.append("ICT Liquidity Sweep (Sell)")
                
        # -- 4. Traditional Patterns --
        if s_patterns:
            if current.get('CDL_ENGULFING') == 100:
                 score_bullish += WEIGHT_PATTERN_CDL
                 reasons_bullish.append("Bullish Engulfing")
            elif current.get('CDL_ENGULFING') == -100:
                 score_bearish += WEIGHT_PATTERN_CDL
                 reasons_bearish.append("Bearish Engulfing")
            
            if current.get('Pattern_DoubleBottom'):
                 score_bullish += WEIGHT_PATTERN_CHART
                 reasons_bullish.append("Double Bottom")

            # -- Advanced Patterns (H&S, Fibs, Pinbars) --
            if current.get('Pattern_InvHeadAndShoulders'):
                 score_bullish += WEIGHT_PATTERN_CHART * 1.5
                 reasons_bullish.append("Inverse Head & Shoulders")
            if current.get('Pattern_HeadAndShoulders'):
                 score_bearish += WEIGHT_PATTERN_CHART * 1.5
                 reasons_bearish.append("Head & Shoulders")
            
            if current.get('CDL_HAMMER'): # Bullish Pinbar
                 score_bullish += WEIGHT_PATTERN_CDL
                 reasons_bullish.append("Bullish Hammer")
            if current.get('CDL_SHOOTING_STAR'): # Bearish Pinbar
                 score_bearish += WEIGHT_PATTERN_CDL
                 reasons_bearish.append("Bearish Shooting Star")
                 
            if current.get('Near_Fib_Level'):
                 # Ambiguous check, handled by price action context
                 pass

        # -- INSTITUTIONAL DATA (Liquidations & Funding) --
        # We only run this if we have a symbol context (df usually doesn't carry symbol name natively in pandas_ta flow, 
        # but we can try basic market checks or skip if symbol not passed. 
        # Assuming we might not have symbol string here easily, but let's check args)
        # For now, we'll try to use specific flags if passed, or assume we skip if no symbol access.
        # Actually, BotEngine calls this. Let's assume we want to integrate it later via 'feature_flags' or 
        # enable it if we are sure it's fast enough. 
        # Since these are API calls, we should be careful. 
        # Ideally, 'df' should have these pre-fetched columns or we pass them in 'feature_flags'.
        
        # Let's assume feature_flags contains 'deriv_score' and 'liq_analysis' passed from BotEngine
        if feature_flags:
            deriv_score = feature_flags.get('deriv_score', {})
            liq_analysis = feature_flags.get('liq_analysis', {})
            
            # Funding / Derivatives
            if deriv_score.get('bias') == 'BULLISH':
                 score_bullish += WEIGHT_INSTITUTIONAL
                 reasons_bullish.append(f"Institutions Bullish: {deriv_score.get('reason')}")
            elif deriv_score.get('bias') == 'BEARISH':
                 score_bearish += WEIGHT_INSTITUTIONAL
                 reasons_bearish.append(f"Institutions Bearish: {deriv_score.get('reason')}")
                 
            # Liquidations
            if liq_analysis.get('signal') == 'BUY':
                 score_bullish += WEIGHT_INSTITUTIONAL
                 reasons_bullish.append(f"Short Squeeze Risk: {liq_analysis.get('reason')}")
            elif liq_analysis.get('signal') == 'SELL':
                 score_bearish += WEIGHT_INSTITUTIONAL
                 reasons_bearish.append(f"Long Cascade Risk: {liq_analysis.get('reason')}")

        # -- 5. Volume Analysis --
        if s_volume:
            if current.get('VOL_SPIKE') and ema_bullish:
                score_bullish += WEIGHT_VOL_POC
                reasons_bullish.append("Volume Spike + Trend")
                
        # -- 6. Support & Resistance --
        if s_snr:
            if current.get('Near_Support'):
                score_bullish += WEIGHT_SNR * W['RANGING'] # Stronger in ranges
                reasons_bullish.append("Bounce off Support")
            if current.get('Near_Resistance'):
                score_bearish += WEIGHT_SNR * W['RANGING']
                reasons_bearish.append("Rejection at Resistance")

        # -- 6b. WHALE TRACKER Intelligence --
        if self.whale_tracker:
            try:
                whale_data = feature_flags.get('whale_data', {})
                if not whale_data:
                    whale_data = self.whale_tracker.get_signal() if hasattr(self.whale_tracker, 'get_signal') else {}
                whale_bias = whale_data.get('bias', 'NEUTRAL')
                if whale_bias == 'BULLISH':
                    score_bullish += WEIGHT_WHALE
                    reasons_bullish.append(f"Whale Accumulation: {whale_data.get('reason', 'Large buys detected')}")
                elif whale_bias == 'BEARISH':
                    score_bearish += WEIGHT_WHALE
                    reasons_bearish.append(f"Whale Distribution: {whale_data.get('reason', 'Large sells detected')}")
            except Exception as e:
                pass  # Silent fail - non-critical
        
        # -- 6c. FEAR & GREED INDEX --
        if self.fear_greed_trader:
            try:
                fg_data = feature_flags.get('fear_greed_data', {})
                if not fg_data:
                    fg_data = self.fear_greed_trader.get_signal() if hasattr(self.fear_greed_trader, 'get_signal') else {}
                fg_signal = fg_data.get('signal', 'NEUTRAL')
                if fg_signal == 'BUY':
                    score_bullish += WEIGHT_FEAR_GREED
                    reasons_bullish.append(f"Extreme Fear (Contrarian Buy): {fg_data.get('value', '?')}")
                elif fg_signal == 'SELL':
                    score_bearish += WEIGHT_FEAR_GREED
                    reasons_bearish.append(f"Extreme Greed (Contrarian Sell): {fg_data.get('value', '?')}")
            except Exception as e:
                pass
        
        # -- 6d. CORRELATION ANALYSIS --
        if self.correlation_analyzer:
            try:
                corr_data = feature_flags.get('correlation_data', {})
                if not corr_data:
                    corr_data = self.correlation_analyzer.get_signal() if hasattr(self.correlation_analyzer, 'get_signal') else {}
                corr_signal = corr_data.get('signal', 'NEUTRAL')
                if corr_signal == 'BUY':
                    score_bullish += WEIGHT_CORRELATION
                    reasons_bullish.append(f"BTC Correlation Break (Bullish): {corr_data.get('reason', '')}")
                elif corr_signal == 'SELL':
                    score_bearish += WEIGHT_CORRELATION
                    reasons_bearish.append(f"BTC Correlation Break (Bearish): {corr_data.get('reason', '')}")
            except Exception as e:
                pass

        # -- 7. USER STRATEGY PLUGINS --
        for strategy in self.user_strategies:
            try:
                plugin_result = strategy.analyze(df)
                plugin_signal = plugin_result.get('signal', 'NEUTRAL')
                plugin_score = plugin_result.get('score', 0) * strategy.weight
                plugin_reason = f"[{strategy.name}] {plugin_result.get('reason', '')}"
                
                if plugin_signal == 'BUY':
                    score_bullish += plugin_score
                    reasons_bullish.append(plugin_reason)
                elif plugin_signal == 'SELL':
                    score_bearish += plugin_score
                    reasons_bearish.append(plugin_reason)
            except Exception as e:
                print(f"[PLUGIN ERROR] {strategy.name}: {e}")

        # -- 4. ML / DATA SCIENCE LAYER --
        if self.ml_scorer:
             try:
                 ml_pred = self.ml_scorer.predict(df)
                 ml_score = ml_pred.get('score', 0.5)
                 
                 # Boost/Penalty based on ML Confidence
                 if ml_score > 0.7:
                     score_bullish *= 1.2
                     reasons_bullish.append(f"AI Model Confidence High ({ml_score:.2f})")
                 elif ml_score < 0.3:
                     # If AI says drop, dampen bullish score
                     score_bullish *= 0.5
                     score_bearish *= 1.2
                     reasons_bearish.append(f"AI Model Bearish Prediction ({ml_score:.2f})")
             except Exception:
                 ml_score = 0.5

        # -- Final Decision Logic --
        # Sniper Mode: Requires Confluence from different categories
        signal = "NEUTRAL"
        reason = "Wait"
        
        # Dynamic Thresholds based on Regime - LOWERED for more active trading
        thresh_bull = 4.0  # Was 5.0 - now more aggressive
        thresh_bear = 4.0  # Was 5.0
        
        if regime == 'RANGING':
            # Still require higher score in ranging to avoid fakeouts
            thresh_bull = 5.0  # Was 6.0
            thresh_bear = 5.0  # Was 6.0
            
        # ============ FIX 34: EXPANDED CONFLUENCE CATEGORIES ============
        # Was only 5 categories (TREND, MOMENTUM, STRUCTURE, VOLUME, INTELLIGENCE)
        # Now includes INSTITUTIONAL, SENTIMENT, MACRO to capture more signal types
        def classify_reasons(reasons):
            cats = set()
            for r in reasons:
                if "EMA" in r or "Trend" in r or "MACD" in r: cats.add('TREND')
                if "RSI" in r or "Divergence" in r or "Momentum" in r: cats.add('MOMENTUM')
                if "BOS" in r or "FVG" in r or "Support" in r or "Resistance" in r or "Sweep" in r or "Order Block" in r: cats.add('STRUCTURE')
                if "Volume" in r or "OBV" in r: cats.add('VOLUME')
                if "Moon" in r or "AI" in r or "Sniper" in r: cats.add('INTELLIGENCE')
                if "Whale" in r or "Institution" in r or "Liquidat" in r or "Funding" in r or "Squeeze" in r: cats.add('INSTITUTIONAL')
                if "Fear" in r or "Greed" in r or "Sentiment" in r: cats.add('SENTIMENT')
                if "Correlation" in r or "Harmonic" in r or "Pattern" in r or "Engulfing" in r or "Hammer" in r: cats.add('MACRO')
            return cats
        
        categories = classify_reasons(reasons_bullish)
        confluence_count = len(categories)
        
        categories_bear = classify_reasons(reasons_bearish)
        confluence_bear = len(categories_bear)
        
        # -- SNIPER VALIDATION --
        sniper_score = 0
        if score_bullish > 0 or score_bearish > 0:
            current_price = df.iloc[-1]['close']
            # Tentative signal for analysis
            tentative_signal = {
                'signal': 'BUY' if score_bullish > score_bearish else 'SELL',
                'debug': {'confluence_bull': confluence_count, 'confluence_bear': confluence_bear}
            }
            
            # Run Sniper
            s_res = self.sniper.calculate_score(df, tentative_signal, current_price, is_mtf_aligned=mtf_aligned)
            sniper_score = s_res['score']
            s_scaled = sniper_score / 10.0
            
            # ============ FIX 43: SNIPER PROGRESSIVE DAMPENING ============
            # Was: hard veto at < 50 (too harsh, killed 30%+ valid trades)
            # Now: progressive dampening with only hard veto at < 30
            if sniper_score < 30:  # F- Grade -> HARD VETO (only truly bad setups)
                 score_bullish = 0
                 score_bearish = 0
                 reasons_bullish.append(f"Sniper Veto: Very Low Quality ({sniper_score})")
                 reasons_bearish.append(f"Sniper Veto: Very Low Quality ({sniper_score})")
            elif sniper_score < 50:  # D/F Grade -> HEAVY DAMPEN (30%) instead of veto
                 if tentative_signal['signal'] == 'BUY':
                     score_bullish *= 0.3
                     reasons_bullish.append(f"Sniper Heavy Dampen: {s_res['grade']} ({sniper_score})")
                 else:
                     score_bearish *= 0.3
                     reasons_bearish.append(f"Sniper Heavy Dampen: {s_res['grade']} ({sniper_score})")
            elif sniper_score >= 70:  # A/B Grade -> BOOST
                 if tentative_signal['signal'] == 'BUY':
                     score_bullish = max(score_bullish, s_scaled)
                     reasons_bullish.append(f"Sniper Boost: {s_res['grade']} ({sniper_score})")
                 else:
                     score_bearish = max(score_bearish, s_scaled)
                     reasons_bearish.append(f"Sniper Boost: {s_res['grade']} ({sniper_score})")
            else:  # C/D Grade -> Average (existing behavior)
                 if tentative_signal['signal'] == 'BUY':
                     score_bullish = (score_bullish + s_scaled) / 2
                     reasons_bullish.append(f"Sniper Dampened: {s_res['grade']} ({sniper_score})")
                 else:
                     score_bearish = (score_bearish + s_scaled) / 2
                     reasons_bearish.append(f"Sniper Dampened: {s_res['grade']} ({sniper_score})")

        min_confluence = self._get_setting('MIN_CONFLUENCE', 1) 
        
        # ============ FIX 42: REGIME-ADAPTIVE NET SCORE THRESHOLD ============
        # Was: fixed 2.0 for all regimes (too strict in ranging, too loose in volatile)
        net_threshold = 2.0  # Default
        if regime == 'RANGING':
            net_threshold = 1.0   # Lower — S/R bounces are inherently balanced
        elif regime == 'VOLATILE':
            net_threshold = 2.5   # Higher — need stronger conviction in chaos
        elif regime in ('BULLISH', 'BEARISH'):
            net_threshold = 1.5   # Slightly lower — clear direction helps
        
        # Bullish Decision
        if score_bullish >= thresh_bull and mtf_aligned:
             # NET SCORE FILTER: Reject conflicting signals
             net_score = score_bullish - score_bearish
             if net_score < net_threshold:
                 reason = f"Conflicting Signals: Bull {score_bullish:.1f} vs Bear {score_bearish:.1f} (net {net_score:.1f} < {net_threshold})"
             elif confluence_count >= min_confluence:
                  signal = "BUY"
                  reason = f"sniper_entry ({score_bullish:.1f}): " + ", ".join(reasons_bullish)
             else:
                  reason = f"Wait: High Score ({score_bullish:.1f}) but Low Confluence ({confluence_count}/{min_confluence})"

        # Bearish Decision
        if score_bearish >= thresh_bear and mtf_aligned:
             # NET SCORE FILTER: Reject conflicting signals
             net_score_bear = score_bearish - score_bullish
             if net_score_bear < net_threshold:
                 if signal == "NEUTRAL":
                     reason = f"Conflicting Signals: Bear {score_bearish:.1f} vs Bull {score_bullish:.1f} (net {net_score_bear:.1f} < {net_threshold})"
             elif confluence_bear >= min_confluence:
                  signal = "SELL"
                  reason = f"sniper_entry ({score_bearish:.1f}): " + ", ".join(reasons_bearish)
             elif signal == "NEUTRAL": 
                  reason = f"Wait: High Score ({score_bearish:.1f}) but Low Confluence ({confluence_bear}/{min_confluence})"
             
        # Add regime info to return
        return {
            'signal': signal,
            'reason': reason,
            'regime': regime,
            'score_bullish': score_bullish,
            'score_bearish': score_bearish,
            'reasons_bullish': reasons_bullish,
            'reasons_bearish': reasons_bearish,
            'ml_score': ml_score if 'ml_score' in locals() else 0.5,
            'astro_phase': moon_phase if 'moon_phase' in locals() else "N/A",
            'debug': {
                'thresh_bull': thresh_bull,
                'thresh_bear': thresh_bear,
                'mtf_aligned': mtf_aligned,
                'confluence_bull': confluence_count,
                'confluence_bear': confluence_bear,
                'min_confluence': min_confluence,
                'categories_bull': list(categories),
                'categories_bear': list(categories_bear)
            }
        }
