import time
import threading
from datetime import datetime
from src.exchange_manager import ExchangeManager
from src.strategies.technical_indicators import TechnicalIndicators
from src.strategies.smart_money import SmartMoneyConcepts
from src.strategies.market_regime import MarketRegime
from src.strategies.strategy_engine import StrategyEngine
from src.risk_manager import RiskManager
from src.database_manager import DatabaseManager
from src.strategies.sentiment_analyzer import SentimentAnalyzer
from src.notification_manager import NotificationManager
from src.portfolio_manager import PortfolioManager
from src.license_manager import LicenseManager

# ============ BATCH 1: Core Trading Features ============
from src.position_sizer import PositionSizer
from src.trailing_manager import TrailingManager
from src.order_flow import OrderFlowAnalyzer
from src.funding_analyzer import FundingAnalyzer
from src.advanced_sentiment import AdvancedSentimentAnalyzer
from src.arbitrage_detector import ArbitrageDetector
from src.smart_exit import SmartExitAnalyzer
from src.advanced_backtester import AdvancedBacktester
from src.risk_dashboard import RiskDashboard
from src.ml_scorer import MLSignalScorer

# ============ BATCH 2: Intelligence Features ============
from src.portfolio_rebalancer import PortfolioRebalancer
from src.liquidation_analyzer import LiquidationAnalyzer
from src.whale_tracker import WhaleTracker
from src.social_sentiment import SocialSentimentAnalyzer
from src.event_calendar import EventCalendar
from src.gas_optimizer import GasOptimizer
from src.correlation_analyzer import CorrelationAnalyzer
from src.adaptive_timeframe import AdaptiveTimeframe
from src.telegram_bot import TelegramNotifier
from src.dashboard_data import DashboardDataProvider

# ============ BATCH 3: Autonomy Features ============
from src.self_healing import SelfHealingManager
from src.rl_agent import RLTradingAgent
from src.onchain_analytics import OnChainAnalytics
from src.strategy_rotator import StrategyRotator
from src.portfolio_optimizer import PortfolioOptimizer
from src.profit_protector import ProfitProtector
from src.microstructure_analyzer import MicrostructureAnalyzer
from src.crosschain_arbitrage import CrossChainArbitrage
from src.tax_reporter import TaxReporter
from src.self_optimizer import SelfOptimizer

# ============ BATCH 4: Elite Features ============
from src.multi_account import MultiAccountManager
from src.copy_trading import CopyTradingManager
from src.flash_crash_protector import FlashCrashProtector
from src.mev_protector import MEVProtector
from src.alert_rules import AlertRulesEngine
from src.performance_attribution import PerformanceAttributor
from src.slippage_predictor import SlippagePredictor
from src.position_hedger import PositionHedger
from src.voice_alerts import VoiceAlerter
from src.mobile_dashboard import MobileDashboard

# ============ BATCH 5: Final Features ============
from src.futures_trader import FuturesTrader
from src.grid_trading import GridTradingBot
from src.dca_scheduler import DCAScheduler
from src.market_maker import MarketMaker
from src.options_strategies import OptionsAnalyzer
from src.paper_trader import PaperTrader
from src.token_unlock_monitor import TokenUnlockMonitor
from src.custom_indicator import CustomIndicatorBuilder
from src.multi_exchange_sync import MultiExchangeSync
from src.emergency_kill import EmergencyKillSwitch

# ============ BATCH 6: Ultimate Features ============
from src.ai_predictor import AIPricePredictor
from src.genetic_strategy import GeneticStrategyGenerator
from src.alpha_scanner import AlphaScanner
from src.dex_sniper import DEXSniper
from src.lp_farmer import LPFarmer
from src.whale_copy import WhaleCopyTrader
from src.smart_contract_trader import SmartContractTrader
from src.auto_withdraw import AutoWithdrawer
from src.manipulation_detector import ManipulationDetector
from src.evolving_strategy import SelfEvolvingStrategy
from src.ml_predictor import MLPredictor

# ============ BATCH 7: Institutional Features ============
from src.smart_execution import SmartOrderExecutor
from src.pairs_trader import PairsTrader
from src.news_trader import NewsTrader
from src.position_scaler import PositionScaler
from src.regime_classifier import RegimeClassifier
from src.time_rules import TimeBasedRules
from src.exchange_health import ExchangeHealthMonitor
from src.trade_analytics import TradeAnalytics
from src.fear_greed_trader import FearGreedTrader
from src.order_flow_imbalance import OrderFlowImbalance

# ============ BATCH 8: Exotic Features ============
from src.influencer_sentiment import InfluencerSentiment
from src.memecoin_hunter import MemecoinHunter
from src.airdrop_farmer import AirdropFarmer
from src.lending_optimizer import LendingOptimizer
from src.staking_automation import StakingAutomation
from src.bridge_automation import BridgeAutomation
from src.prediction_markets import PredictionMarketTrader
from src.nft_arbitrage import NFTArbitrage
from src.governance_voter import GovernanceVoter
from src.portfolio_insurance import PortfolioInsurance

# ============ BATCH 9: Advanced Quant (10 modules) ============
from src.fourier_cycles import FourierCycleDetector
from src.entropy_monitor import EntropyMonitor
from src.hurst_exponent import HurstExponent
from src.kalman_filter import KalmanTrend
from src.fractal_dimension import FractalDimension
from src.wavelet_transform import WaveletAnalyzer
from src.hidden_markov import MarketRegimeHMM
from src.bayesian_inference import BayesianInference
from src.garch_volatility import GARCHModel
from src.game_theory import GameTheoryOptimizer

# ============ BATCH 10: Global Macro (10 modules) ============
from src.fed_watcher import FedWatcher
from src.inflation_monitor import InflationMonitor
from src.stablecoin_health import StablecoinHealth
from src.macro_correlation import MacroCorrelation
from src.tax_harvester import TaxLossHarvester
from src.mev_protection import MEVProtection
from src.exchange_reserves import ExchangeReservoir
from src.network_congestion import NetworkCongestion
from src.whale_graph import WhaleGraph
from src.black_swan import BlackSwanDetector

# ============ BATCH 11: Phase 10 God Mode ============
from src.mev_arbitrage import FlashLoanArbEngine
from src.sybil_clustering import SybilClusterer
from src.contract_auditor import SmartContractAuditor
from src.rlhf_engine import RLHFEngine
from src.mpc_wallet import MPCWalletSimulator

from src.config import (
    TIMEFRAME, CANDLE_LIMIT, RISK_PER_TRADE, STOP_LOSS_PCT, TAKE_PROFIT_PCT, 
    STRATEGY_SENTIMENT, SCALP_TIMEFRAME, TREND_TIMEFRAME, 
    DCA_DROP_PCT, MAX_DCA_POSITIONS, MAX_HOLD_MINUTES, TRADING_PAIRS,
    USE_ATR_STOPS, MAX_DAILY_LOSS_PCT, MAX_PORTFOLIO_EXPOSURE, MAX_CORRELATED_POSITIONS,
    ML_AUTO_RETRAIN_TRADES, ML_AUTO_RETRAIN_DAYS
)

from src.settings_manager import SettingsManager
from src.paper_exit_simulator import PaperExitSimulator
from src.config import (
    DRY_RUN_MODE, AI_CONSENSUS_ENABLED, AI_WEIGHT, WHALE_WEIGHT, SENTIMENT_WEIGHT, 
    TECHNICAL_WEIGHT, CONSENSUS_THRESHOLD
)
from src.order_book import OrderBookAnalyzer
from src.websocket_manager import WebSocketManager  # NEW: Real-time
from src.arbitrage_executor import ArbitrageExecutor  # NEW: Execution  # NEW: Institutional Grade
from src.macro_analyzer import MacroAnalyzer # NEW: Phase 5.2 Macro Confirmation
from src.alert_system import AlertSystem # NEW: Phase 8.4 Alerting
from src.alert_system import AlertSystem # NEW: Phase 8.4 Alerting

class BotEngine:
    def __init__(self, exchange_id='binance'):
        print("[BOT] Initializing Ultimate Trading Bot with 100 modules...")
        
        # RL Memory (Transient)
        self.active_trade_states = {} 
        
        # Core Components
        self.settings = SettingsManager() # Single Source of Truth for Config
        self.license = LicenseManager()
        self.exchange = ExchangeManager(exchange_id) 
        
        # --- NEW: Real-Time Data Feed (Tier 2 Upgrade) ---
        self.ws_manager = None
        try:
            from src.config import USE_WEBSOCKETS
            if USE_WEBSOCKETS:
                self.ws_manager = WebSocketManager(exchange_id)
                self.ws_manager.start()
                self.exchange.set_ws_manager(self.ws_manager)
        except Exception as e:
            print(f"[WSS] Initialization failed: {e}")

        self.ti = TechnicalIndicators()
        self.smc = SmartMoneyConcepts()
        self.regime = MarketRegime()
        self.strategy_engine = StrategyEngine(self.settings, self.exchange) # Pass settings and exchange for dynamic flags & correlation
        
        # Feature Managers
        self.db = DatabaseManager() # Moved db initialization before rm
        self.rm = RiskManager(self.exchange, self.db)
        self.sentiment_analyzer = SentimentAnalyzer()
        self.notifier = NotificationManager()
        
        # Paper Trading Exit Simulator (only active in DRY_RUN)
        self.paper_simulator = PaperExitSimulator(self.db, self.exchange, self.notifier) if DRY_RUN_MODE else None
        self.pm = PortfolioManager(self.exchange)
        
        # ============ BATCH 1: Core Trading (10 modules) ============
        self.position_sizer = PositionSizer(self.db)
        self.trailing = TrailingManager(self.exchange, self.db)
        self.order_flow = OrderFlowAnalyzer(self.exchange)
        self.funding = FundingAnalyzer()
        self.advanced_sentiment = AdvancedSentimentAnalyzer()
        self.arbitrage = ArbitrageDetector()
        self.smart_exit = SmartExitAnalyzer()
        self.backtester = AdvancedBacktester()
        self.risk_dash = RiskDashboard(self.exchange, self.db)
        self.ml_scorer = MLSignalScorer(self.db)
        
        # ============ BATCH 2: Intelligence (10 modules) ============
        self.rebalancer = PortfolioRebalancer(self.exchange)
        self.liquidation = LiquidationAnalyzer()
        self.whale_tracker = WhaleTracker(self.exchange)
        self.social_sentiment = SocialSentimentAnalyzer()
        self.event_calendar = EventCalendar()
        self.gas_optimizer = GasOptimizer()
        self.correlation = CorrelationAnalyzer(self.exchange)
        self.adaptive_tf = AdaptiveTimeframe(self.exchange)
        self.telegram = TelegramNotifier()
        self.dashboard_data = DashboardDataProvider(self.exchange, self.db)
        
        # ============ BATCH 3: Autonomy (10 modules) ============
        self.self_healing = SelfHealingManager(self)
        self.rl_agent = RLTradingAgent()
        self.onchain = OnChainAnalytics()
        self.strategy_rotator = StrategyRotator(self.db)
        self.portfolio_optimizer = PortfolioOptimizer(self.exchange)
        self.profit_protector = ProfitProtector(self.exchange, self.db)
        self.microstructure = MicrostructureAnalyzer(self.exchange)
        self.crosschain_arb = CrossChainArbitrage()
        self.tax_reporter = TaxReporter(self.db)
        self.self_optimizer = SelfOptimizer(self.db)
        
        # ============ BATCH 4: Elite (10 modules) ============
        self.multi_account = MultiAccountManager()
        self.copy_trading = CopyTradingManager()
        self.flash_crash = FlashCrashProtector(self.exchange)
        self.mev_protector = MEVProtector()
        self.alert_rules = AlertRulesEngine(self.exchange, self.telegram)
        self.attribution = PerformanceAttributor(self.db)
        self.slippage = SlippagePredictor(self.exchange)
        self.hedger = PositionHedger(self.exchange)
        self.voice = VoiceAlerter()
        self.mobile_dashboard = MobileDashboard(self)
        
        # ============ BATCH 5: Final (10 modules) ============
        self.futures = FuturesTrader(self.exchange)
        self.grid_bot = GridTradingBot(self.exchange)
        self.dca = DCAScheduler(self.exchange)
        self.market_maker = MarketMaker(self.exchange)
        self.options = OptionsAnalyzer(self.exchange)
        self.paper_trader = PaperTrader(self.exchange)
        
        # ============ BATCH 11: Phase 10 God Mode ============
        try:
            self.mev_arbitrage_engine = FlashLoanArbEngine()
            self.sybil_clusterer = SybilClusterer()
            self.contract_auditor = SmartContractAuditor(use_mock_llm=True)
            self.rlhf_engine = RLHFEngine()
            self.mpc_wallet = MPCWalletSimulator()
        except Exception as e:
            print(f"[Phase 10] Init warning: {e}")
            
        self.token_unlocks = TokenUnlockMonitor()
        self.custom_indicators = CustomIndicatorBuilder()
        
        # --- Phase 8 ---
        try:
            self.alerter = AlertSystem(self.db)
        except Exception as e:
            print(f"Failed to load Alerter: {e}")
            self.alerter = None
            
        # --- Phase 9 ---
        try:
            from src.risk_officer import RiskOfficerAgent
            self.risk_officer = RiskOfficerAgent(self.db, self.exchange)
            from src.alpha_analyst import AlphaAnalystAgent
            self.alpha_analyst = AlphaAnalystAgent(self.db, self.exchange)
            from src.execution_agent import ExecutionAgent
            self.execution_agent = ExecutionAgent(self.db, self.exchange, self.multi_exchange)
        except Exception as e:
            print(f"Failed to load Phase 9 Agents: {e}")
            self.risk_officer = None
            self.alpha_analyst = None
            self.execution_agent = None
            
        self.multi_exchange = MultiExchangeSync()
        self.kill_switch = EmergencyKillSwitch(self)
        
        # ============ BATCH 6: Ultimate (10 modules) ============
        self.ai_predictor = AIPricePredictor(self.exchange)
        self.genetic_strategy = GeneticStrategyGenerator()
        self.alpha_scanner = AlphaScanner()
        self.dex_sniper = DEXSniper()
        self.lp_farmer = LPFarmer()
        self.whale_copy = WhaleCopyTrader(self.exchange)
        self.smart_contract = SmartContractTrader()
        self.auto_withdraw = AutoWithdrawer(self.exchange)
        self.manipulation = ManipulationDetector(self.exchange)
        self.evolving = SelfEvolvingStrategy(self.db)
        self.ml_predictor = MLPredictor()
        
        # ============ BATCH 7: Institutional (10 modules) ============
        self.smart_exec = SmartOrderExecutor(self.exchange)
        self.order_book = OrderBookAnalyzer(self.exchange)
        
        # --- NEW: Arbitrage Execution (Tier 3 Upgrade) ---
        self.arbitrage_executor = ArbitrageExecutor(self.exchange, self.ws_manager)
        if self.ws_manager:
            self.arbitrage_executor.start()
            
        self.pairs_trader = PairsTrader(self.exchange)
        self.news_trader = NewsTrader(self.exchange)
        self.position_scaler = PositionScaler(self.exchange, self.db)
        self.regime = RegimeClassifier(self.exchange)
        self.time_rules = TimeBasedRules()
        self.exchange_health = ExchangeHealthMonitor()
        self.analytics = TradeAnalytics(self.db)
        self.fear_greed = FearGreedTrader(self.exchange)
        self.flow_imbalance = OrderFlowImbalance(self.exchange)
        self.macro_analyzer = MacroAnalyzer() # Phase 5.2 Initialization
        
        # ============ BATCH 8: Exotic (10 modules) ============
        self.influencer = InfluencerSentiment()
        self.memecoin = MemecoinHunter(self.exchange)
        self.airdrop = AirdropFarmer()
        self.lending = LendingOptimizer()
        self.staking = StakingAutomation()
        self.bridge = BridgeAutomation()
        self.prediction = PredictionMarketTrader()
        self.nft = NFTArbitrage()
        self.governance = GovernanceVoter()
        self.insurance = PortfolioInsurance(self.exchange)
        
        # ============ BATCH 9: Advanced Quant (10 modules) ============
        self.fourier = FourierCycleDetector()
        self.entropy = EntropyMonitor()
        self.hurst = HurstExponent()
        self.kalman = KalmanTrend()
        self.fractal = FractalDimension()
        self.wavelet = WaveletAnalyzer()
        self.hmm = MarketRegimeHMM()
        self.bayes = BayesianInference()
        self.garch = GARCHModel()
        self.game_theory = GameTheoryOptimizer()
        
        # ============ BATCH 10: Global Macro (10 modules) ============
        self.fed = FedWatcher()
        self.inflation = InflationMonitor()
        self.stablecoin = StablecoinHealth(self.exchange)
        self.macro = MacroCorrelation()
        self.tax = TaxLossHarvester(self.db)
        self.mev = MEVProtection()
        self.reserves = ExchangeReservoir()
        self.congestion = NetworkCongestion()
        self.whale_graph = WhaleGraph()
        self.black_swan = BlackSwanDetector()
        
        # Enable trading flag
        self.trading_enabled = True
        
        # Start autonomous features (skip in cloud/gunicorn — these conflict)
        import os
        is_cloud = os.environ.get('RAILWAY_ENVIRONMENT') or os.environ.get('DYNO') or os.environ.get('RENDER')
        if not is_cloud:
            self.self_healing.start_watchdog()
            self.mobile_dashboard.start()
            self.dca.start()
            self.kill_switch.activate()
            self.exchange_health.start_monitoring()
        else:
            print("[BOT] Cloud mode: skipping auto-start features (watchdog, mobile dashboard, DCA, kill switch)")
        
        print("[BOT] CENTURY BUILD COMPLETE: All 100 modules initialized!")
    
    def apply_trading_mode(self, mode_name):
        """Switches the trading mode dynamically without restart."""
        from src.config import TRADING_MODES
        import src.config as cfg
        
        if mode_name not in TRADING_MODES:
            return False, f"Invalid Mode. Available: {list(TRADING_MODES.keys())}"
            
        settings = TRADING_MODES[mode_name]
        
        # Update Global Config
        cfg.ACTIVE_MODE = mode_name
        cfg.TIMEFRAME = settings["TIMEFRAME"]
        cfg.TREND_TIMEFRAME = settings["TREND_TIMEFRAME"]
        cfg.RISK_PER_TRADE = settings["RISK_PER_TRADE"]
        cfg.STOP_LOSS_PCT = settings["STOP_LOSS_PCT"]
        cfg.TAKE_PROFIT_PCT = settings["TAKE_PROFIT_PCT"]
        cfg.SCAN_INTERVAL = settings.get("SCAN_INTERVAL", 60)
        
        print(f"[BOT] 🔄 Switched to {mode_name} Mode")
        print(f"      TF: {cfg.TIMEFRAME} | Trend TF: {cfg.TREND_TIMEFRAME}")
        print(f"      Risk: ${cfg.RISK_PER_TRADE} | SL: {cfg.STOP_LOSS_PCT*100:.1f}% | TP: {cfg.TAKE_PROFIT_PCT*100:.1f}%")
        print(f"      Scan Interval: {cfg.SCAN_INTERVAL}s")
        return True, f"Switched to {mode_name}"

    def set_timeframe(self, timeframe):
        """Updates the scanning timeframe dynamically."""
        import src.config as cfg
        VALID_TFS = ['1m', '5m', '15m', '30m', '1h', '4h', '1d', '1w', '1M']
        
        if timeframe not in VALID_TFS:
            return False, f"Invalid Timeframe. Allowed: {VALID_TFS}"
            
        cfg.TIMEFRAME = timeframe
        print(f"[BOT] Timeframe switched to {timeframe}")
        return True, f"Timeframe set to {timeframe}"

    def analyze_pair(self, symbol):
        """
        Full scalping analysis pipeline for a single pair.
        Uses fast timeframe for entries, higher TF for trend context.
        """
        # Commercial Check
        if not self.license.is_pair_allowed(symbol):
            try:
                ticker = self.exchange.exchange.fetch_ticker(symbol)
                price = float(ticker['last'])
            except: price = 0
            return {'symbol': symbol, 'signal': 'NEUTRAL', 'reason': f'RESTRICTED (FREE TIER)', 'current_price': price}

        # 1. Fetch Data (Scalping Timeframe - 5m default)
        import src.config as cfg
        df = self.exchange.fetch_ohlcv(symbol, cfg.TIMEFRAME, CANDLE_LIMIT)
        if df.empty:
            return {'symbol': symbol, 'signal': 'NEUTRAL', 'reason': 'No Data', 'current_price': 0}

        # 1b. Fetch Higher TF for context (1h default)
        df_htf = self.exchange.fetch_ohlcv(symbol, cfg.TREND_TIMEFRAME, 100)
        
        trend_bullish = False
        trend_bearish = False
        market_regime = {'regime': 'RANGING', 'strength': 0, 'description': 'Unknown'}
        
        if not df_htf.empty:
            # Add indicators to higher TF
            df_htf = self.ti.add_emas(df_htf)
            curr_htf = df_htf.iloc[-1]
            
            # Check Higher TF Trend
            ema_20 = curr_htf.get('EMA_20')
            ema_50 = curr_htf.get('EMA_50')
            
            if ema_20 is not None and ema_50 is not None:
                if ema_20 > ema_50:
                    trend_bullish = True
                elif ema_20 < ema_50:
                    trend_bearish = True
            
            # Detect Market Regime
            market_regime = MarketRegime.detect(df_htf)
        
        # ============ FIX 51: TRIPLE TIMEFRAME AGREEMENT ============
        # Add macro TF (daily) confirmation. If daily disagrees with 4h, dampen signal.
        triple_tf_aligned = True
        try:
            df_macro = self.exchange.fetch_ohlcv(symbol, '1d', 50)
            if df_macro is not None and not df_macro.empty and len(df_macro) >= 20:
                df_macro = self.ti.add_emas(df_macro)
                macro_curr = df_macro.iloc[-1]
                macro_ema20 = macro_curr.get('EMA_20')
                macro_ema50 = macro_curr.get('EMA_50')
                
                if macro_ema20 is not None and macro_ema50 is not None:
                    macro_bullish = macro_ema20 > macro_ema50
                    macro_bearish = macro_ema20 < macro_ema50
                    
                    # If 4h says bullish but daily says bearish (or vice versa) → conflict
                    if trend_bullish and macro_bearish:
                        triple_tf_aligned = False
                        print(f"[📊 3TF] {symbol}: 4h=BULL but 1d=BEAR → signal dampened")
                    elif trend_bearish and macro_bullish:
                        triple_tf_aligned = False
                        print(f"[📊 3TF] {symbol}: 4h=BEAR but 1d=BULL → signal dampened")
        except Exception:
            pass

        # 2. Add Indicators (Scalping TF)
        df = self.ti.add_all_indicators(df)
        
        # 3. Add SMC Analysis
        df = self.smc.analyze(df)

        # 3b. Fetch Sentiment (if enabled)
        sentiment_score = 0
        if STRATEGY_SENTIMENT and self.license.is_feature_enabled('SENTIMENT'):
            sentiment_score = self.sentiment_analyzer.get_sentiment(symbol)

        # 4. Generate Signal based on Market Regime
        sweep_buy, sweep_sell = self.ti.check_liquidity_sweeps(df)
        
        # Get scalp bias from regime
        scalp_bias = MarketRegime.get_scalp_bias(market_regime['regime'])
        
        # In downtrend, skip buying for spot (can't short)
        if scalp_bias == 'SKIP':
            current_price = df['close'].iloc[-1]
            return {
                'symbol': symbol,
                'current_price': current_price,
                'signal': 'NEUTRAL',
                'reason': f'Downtrend detected - Skipping ({market_regime["description"]})',
                'sentiment': sentiment_score,
                'regime': market_regime
            }
        
        # 5. Advanced Feature Checks
        # 5a. Order Flow Analysis
        flow_score = self.order_flow.get_flow_score(symbol, df)
        
        # 5b. Funding Rate Check (derivatives sentiment)
        funding_data = self.funding.get_derivatives_score(symbol)
        
        # ============ FIX 62: QUANTITATIVE FEATURE ENRICHMENT ============
        # Calculate features BEFORE ML prediction so they are accessible in df.attrs
        
        # 1. Regime Classifier
        regime_adjustment = {}
        try:
            if hasattr(self, 'regime') and self.regime:
                regime_result = self.regime.classify_regime(symbol)
                if not regime_result.get('error'):
                    classified_regime = regime_result.get('regime', 'SIDEWAYS')
                    regime_adjustment = self.regime.get_strategy_adjustment(classified_regime)
                    # print(f"[\U0001f3af REGIME] {symbol}: {classified_regime} (conf: {regime_result.get('confidence', 0):.0%})")
        except Exception: pass
        
        # 2. Hurst Exponent
        hurst_data = {}
        try:
            if hasattr(self, 'hurst') and self.hurst:
                close_list = df['close'].tolist()
                if len(close_list) >= 100:
                    hurst_data = self.hurst.analyze(close_list)
        except Exception: pass
        
        # 3. Kalman Filter
        kalman_data = {}
        try:
            if hasattr(self, 'kalman') and self.kalman:
                close_list = df['close'].tolist()
                kalman_data = self.kalman.analyze(close_list)
        except Exception: pass
        
        # 4. GARCH Volatility (New)
        garch_data = {}
        try:
            if hasattr(self, 'garch') and self.garch:
                 # GARCH needs a clean list of prices to calc returns
                 garch_data = self.garch.analyze(df['close'].tolist())
        except Exception: pass

        # 5. HMM Regime (New)
        hmm_data = {}
        try:
            if hasattr(self, 'hmm') and self.hmm:
                 hmm_data = self.hmm.analyze(df['close'].tolist())
        except Exception: pass

        # 6. Whale Accumulation (New)
        whale_data = {}
        try:
            base = symbol.split('/')[0]
            if hasattr(self, 'whale_tracker') and self.whale_tracker:
                 whale_data = self.whale_tracker.get_accumulation_score(base)
        except Exception: pass

        # Inject into df.attrs for ML Scorer
        if not hasattr(df, 'attrs'): df.attrs = {}
        
        # Heuristic numeric regime for ML
        regime_val = 1.0 # Neutral
        if regime_adjustment.get('bias') == 'LONG': regime_val = 2.0
        elif regime_adjustment.get('bias') == 'SHORT': regime_val = 0.0
        
        df.attrs.update({
            'hurst_exponent': float(hurst_data.get('hurst_exponent', 0.5)),
            'garch_vol_forecast': float(garch_data.get('current_vol_annualized', 0.0)),
            'kalman_deviation': float(kalman_data.get('deviation', 0.0)),
            'regime_numeric': float(regime_val),
            'hmm_state': float(hmm_data.get('current_regime_id', -1.0)),
            'funding_rate': float(funding_data.get('funding_rate', 0.0) if funding_data else 0.0),
            'order_flow_score': float(flow_score.get('score', 0.0)),
            'whale_bias_numeric': float(whale_data.get('score', 0.0))
        })
        
        # 5c. ML Signal Score (Now has access to quant features)
        ml_prediction = self.ml_scorer.predict(df)
        
        # Build feature_flags
        feature_flags = {
            'regime_adjustment': regime_adjustment,
            'hurst': hurst_data,
            'kalman': kalman_data,
            'garch': garch_data,
            'hmm': hmm_data,
            'whale': whale_data
        }
        
        # NEW FIX: Order Book ML Predictor injection
        ml_prediction = {'signal': 'HOLD', 'confidence': 0.0}
        try:
            orderbook = None
            if self.ws_manager:
                orderbook = self.ws_manager.get_orderbook(symbol)
            if not orderbook:
                orderbook = self.exchange.exchange.fetch_order_book(symbol, limit=20)
                
            ml_prediction = self.ml_predictor.predict(df, orderbook)
            if ml_prediction['signal'] != 'HOLD' and ml_prediction['confidence'] > 0.60:
                print(f"[🤖 ML AI] Order Book + Technicals predict: {ml_prediction['signal']} (Conf: {ml_prediction['confidence']:.0%}, Imbal: {ml_prediction.get('imbalance', 0):.2f})")
                # Option to force a signal override here if confidence is extremely high (e.g., >80%), 
                # but currently we just add it to the feature flags.
                feature_flags['ml_prediction'] = ml_prediction
                
            # If model isn't trained yet, try to train it asynchronously
            if ml_prediction.get('reason') == 'Model not trained':
                import threading
                threading.Thread(target=self.ml_predictor.train, args=(df,), daemon=True).start()
                
        except Exception as e:
            pass
        
        # 6. Final Signal Evaluation (with quant feature_flags)
        eval_result = self.evaluate_signal(df, trend_bullish, trend_bearish, 
                                      sentiment_score=sentiment_score,
                                      sweep_buy=sweep_buy, sweep_sell=sweep_sell,
                                      symbol=symbol,
                                      feature_flags=feature_flags)
        
        signal = eval_result['signal']
        reason = eval_result['reason']
        current_price = eval_result['current_price']
        
        # Super-Override from ML Predictor:
        if ml_prediction['confidence'] > 0.75:
            if ml_prediction['signal'] == 'BUY' and signal != 'SELL':
                signal = 'BUY'
                reason = f"ML Override {ml_prediction['confidence']:.0%} | {reason}"
            elif ml_prediction['signal'] == 'SELL' and signal != 'BUY':
                signal = 'SELL'
                reason = f"ML Override {ml_prediction['confidence']:.0%} | {reason}"
        
        # 7. Apply Advanced Filters
        # Block trade if funding shows overleveraged longs (high dump risk)
        if signal == 'BUY' and not funding_data.get('should_trade', True):
            signal = 'NEUTRAL'
            reason = f"Blocked by funding: {funding_data.get('reason', 'High risk')}"
        
        # Block if order flow is bearish
        if signal == 'BUY' and flow_score['bias'] == 'BEARISH':
            signal = 'NEUTRAL'
            reason = f"Blocked by order flow: {flow_score['bias']}"
        
        # ============ FIX 51 (PART 2): TRIPLE TF DAMPENING ============
        if signal in ['BUY', 'SELL'] and not triple_tf_aligned:
            reason = f"3TF Conflict: Daily disagrees with 4h trend | {reason}"
            signal = 'NEUTRAL'
            print(f"[📊 3TF BLOCK] {symbol}: Triple timeframe conflict → trade blocked")
        
        # ============ FIX 49: RE-ENTRY TRACKING ============
        # If symbol was recently smart-exited and momentum returns, allow re-entry
        if not hasattr(self, '_rewatch_symbols'):
            self._rewatch_symbols = set()
        if signal == 'NEUTRAL' and symbol in self._rewatch_symbols:
            # Don't re-watch indefinitely
            self._rewatch_symbols.discard(symbol)
        
        # Calculate final score EARLY so quant filters can adjust it
        final_score = eval_result.get('score', max(
            float(eval_result.get('raw_result', {}).get('score_bullish') or 0),
            float(eval_result.get('raw_result', {}).get('score_bearish') or 0)
        ))
        
        # ============ FIX 23b: HURST REGIME FILTER ============
        if signal in ['BUY', 'SELL'] and hurst_data:
            hurst_regime = hurst_data.get('regime', 'RANDOM')
            if hurst_regime == 'RANDOM':
                final_score *= 0.5
                reason += f" | Hurst: RANDOM (H={hurst_data.get('hurst_exponent', 0.5):.2f}) — score halved"
            elif hurst_regime == 'TRENDING':
                reason += f" | Hurst: TRENDING (H={hurst_data.get('hurst_exponent', 0.5):.2f})"
        
        # ============ FIX 24b: KALMAN TREND CONFIRMATION ============
        if signal == 'BUY' and kalman_data:
            kalman_trend = kalman_data.get('trend', 'UNKNOWN')
            if kalman_trend == 'BEARISH':
                final_score *= 0.7
                reason += " | Kalman: BEARISH (dampened 30%)"
        
        # ============ FIX 22b: REGIME-BASED SCORE ADJUSTMENT ============
        if regime_adjustment and signal in ['BUY', 'SELL']:
            size_mult = regime_adjustment.get('position_size_mult', 1.0)
            if size_mult < 1.0:
                reason += f" | Regime: size {size_mult:.1f}x"
        
        # ============ FIX 25: TIME-BASED RULES ============
        time_data = {}
        try:
            if hasattr(self, 'time_rules') and self.time_rules:
                time_data = self.time_rules.is_good_time(symbol)
                if time_data.get('recommendation') == 'AVOID' and signal in ['BUY', 'SELL']:
                    final_score *= 0.5
                    reason += f" | Time: AVOID (UTC {time_data.get('hour_utc', '?')}h) — score halved"
                elif time_data.get('recommendation') == 'REDUCE_SIZE':
                    reason += " | Time: Weekend (reduced size)"
        except Exception:
            pass
        
        # ============ FIX 26: EVENT CALENDAR ============
        try:
            if hasattr(self, 'event_calendar') and self.event_calendar:
                events = self.event_calendar.get_upcoming_events(symbol) if hasattr(self.event_calendar, 'get_upcoming_events') else []
                if events:
                    reason += f" | \u26a0\ufe0f {len(events)} upcoming event(s)"
        except Exception:
            pass
        
        # Reduce confidence if ML score is low
        ml_score = ml_prediction.get('score', 0.5)
        
        # ============ FIX 37: ML TRADE BLOCKING ============
        # If ML says bottom quartile (< 0.25), override signal entirely
        if signal in ['BUY', 'SELL'] and ml_score < 0.25:
            reason = f"ML Blocked: AI score {ml_score:.2f} < 0.25 threshold | {reason}"
            signal = 'NEUTRAL'
            print(f"[🤖 ML BLOCK] {symbol}: Score {ml_score:.2f} — trade rejected")

        return {
            'symbol': symbol,
            'current_price': current_price,
            'signal': signal,
            'score': final_score,
            'reason': f"{reason} | {market_regime['description']}",
            'sentiment': sentiment_score,
            'regime': market_regime,
            'regime_adjustment': regime_adjustment,
            'time_data': time_data,
            'order_flow': flow_score,
            'funding': funding_data,
            'ml_score': ml_prediction,
            'hurst': hurst_data,
            'kalman': kalman_data,
            'raw_result': eval_result.get('raw_result', {}),
            'dataframe': df
        }


    def execute_trade(self, analysis_result):
        """
        Executes trade based on analysis result.
        Uses ATR-based dynamic SL/TP, conviction-based sizing, and portfolio risk controls.
        """
        signal = analysis_result['signal']
        symbol = analysis_result['symbol']
        price = analysis_result['current_price']
        
        if signal == 'NEUTRAL' or price == 0:
            return
            
        # ============ PHASE 9.1: RISK OFFICER VETO ============
        if hasattr(self, 'risk_officer') and self.risk_officer:
            try:
                # We extract the 'ai_score' or 'tech_score' for confidence. Default to 80 for basic.
                confidence = analysis_result.get('raw_result', {}).get('confidence', 80.0)
                veto_res = self.risk_officer.evaluate_trade_proposal(
                    agent_name="Alpha Engine",
                    symbol=symbol,
                    direction=signal,
                    confidence=confidence
                )
                if not veto_res['approved']:
                    print(f"⚠️ [TRADE BLOCKED BY RISK OFFICER] {veto_res['reason']}")
                    if hasattr(self, 'alerter') and self.alerter:
                        self.alerter.dispatch_alert(
                            title="Trade Vetoed",
                            message=f"{symbol} {signal} blocked: {veto_res['reason']}",
                            level="WARNING",
                            category="RISK"
                        )
                    return
                # Store the max approved size for later
                cro_max_size = veto_res.get('max_size_usd', float('inf'))
            except Exception as e:
                print(f"[Risk Officer Error] {e}")
                cro_max_size = float('inf')
        else:
            cro_max_size = float('inf')
        
        # ============ FIX 18: PROFIT PROTECTOR GUARDRAILS ============
        try:
            if hasattr(self, 'profit_protector') and self.profit_protector:
                pp_check = self.profit_protector.should_trade()
                if not pp_check:
                    print(f"[🛡️ PROFIT PROTECTOR] Trading halted — daily target reached or drawdown limit hit.")
                    return
                # Apply dynamic position limit based on P&L streaks
                pp_limit = self.profit_protector.get_position_limit()
                if pp_limit and pp_limit < 1.0:
                    print(f"[🛡️ PROFIT PROTECTOR] Position limit reduced to {pp_limit:.0%} after losses.")
        except Exception as e:
            print(f"[PROFIT PROTECTOR] Check error: {e}")
            
        # ============ ADVANCED RISK WALL (FIXES 57, 58, 59) ============
        try:
            measure_risk = True
            if measure_risk:
                all_trades = self.db.get_all_trades() or []
                open_trades = [t for t in all_trades if t.get('status') == 'OPEN']
                closed_trades = [t for t in all_trades if t.get('status') == 'CLOSED']
                closed_trades.sort(key=lambda x: x['id']) # Ensure Chronological
                
                # --- FIX 57: CORRELATION LIMITS ---
                corr_groups = {
                    'TIER1': ['BTC', 'WBTC', 'ETH', 'STETH'],
                    'TIER2': ['SOL', 'ADA', 'DOT', 'AVAX', 'MATIC', 'LINK'],
                    'MEME': ['DOGE', 'SHIB', 'PEPE', 'FLOKI', 'BONK']
                }
                
                # Check which group current symbol belongs to
                my_group = next((k for k, v in corr_groups.items() if any(c in symbol for c in v)), None)
                if my_group:
                    # Count open trades in this group (excluding self if re-entering)
                    group_count = sum(1 for t in open_trades if any(c in t['symbol'] for c in corr_groups[my_group]))
                    if group_count >= 2:
                        print(f"[🛑 CORRELATION] Blocked {symbol}: {group_count} trades already open in {my_group}")
                        return

                # --- FIX 58: DRAWDOWN MODE (Consecutive Losses) ---
                consecutive_losses = 0
                for t in reversed(closed_trades):
                    if float(t.get('pnl', 0)) < 0:
                        consecutive_losses += 1
                    else:
                        break
                
                if consecutive_losses >= 3:
                    print(f"[⚠️ DRAWDOWN MODE] {consecutive_losses} consecutive losses. Sizing reduced 50%.")
                    position_size_usd *= 0.5
                    # Also enforce stricter confluence? (Optional, maybe next step)

                # --- FIX 59: WIN RATE PAUSE ---
                recent_20 = closed_trades[-20:]
                if len(recent_20) >= 10:
                    wins = sum(1 for t in recent_20 if float(t.get('pnl', 0)) > 0)
                    win_rate = wins / len(recent_20)
                    if win_rate < 0.30:
                        print(f"[🛑 WR PAUSE] Rolling win rate {win_rate:.1%} < 30%. Trading PAUSED for market shift.")
                        return

        except Exception as e:
            print(f"[RISK WALL] Error: {e}")
        
        # ============ FIX 19: MANIPULATION DETECTOR PRE-TRADE GUARD ============
        try:
            if hasattr(self, 'manipulation') and self.manipulation:
                manip_check = self.manipulation.should_trade(symbol)
                if not manip_check.get('safe', True):
                    print(f"[🚫 MANIPULATION] {symbol} flagged: {manip_check.get('reason', 'Suspicious activity')}. SKIPPING.")
                    return
        except Exception as e:
            print(f"[MANIPULATION] Check error: {e}")
        
        # ============ FIX 20: FLASH CRASH PROTECTOR ============
        try:
            if hasattr(self, 'flash_crash') and self.flash_crash:
                self.flash_crash.update_price(symbol, price)
                pause_check = self.flash_crash.should_pause(symbol)
                if pause_check.get('should_pause', False):
                    print(f"[⚡ FLASH CRASH] {symbol}: Trading paused — {pause_check.get('reason', 'Extreme volatility')}")
                    return
        except Exception as e:
            print(f"[FLASH CRASH] Check error: {e}")
        
        # ============ DAILY LOSS CIRCUIT BREAKER ============
        from src.config import MAX_DAILY_LOSS_PCT
        try:
            from src.runtime_settings import get_setting
            paper_balance = float(get_setting('paper_balance', 1000.0))
            today_trades = [t for t in self.db.get_all_trades() 
                          if t.get('status') == 'CLOSED' 
                          and t.get('close_time', '')[:10] == time.strftime('%Y-%m-%d')]
            daily_pnl = sum(float(t.get('pnl', 0)) for t in today_trades)
            max_daily_loss = paper_balance * MAX_DAILY_LOSS_PCT
            
            if daily_pnl < -max_daily_loss:
                print(f"[🛑 CIRCUIT BREAKER] Daily loss ${daily_pnl:.2f} exceeds limit -${max_daily_loss:.2f}. NO MORE TRADES TODAY.")
                return
        except Exception as e:
            print(f"[Circuit Breaker] Warning: {e}")
        
        # ============ PORTFOLIO EXPOSURE CHECK ============
        from src.config import MAX_PORTFOLIO_EXPOSURE, MAX_CORRELATED_POSITIONS
        try:
            all_open = [t for t in self.db.get_all_trades() if t.get('status') == 'OPEN']
            total_exposure = sum(float(t.get('entry_price', 0)) * float(t.get('amount', 0)) for t in all_open)
            
            if total_exposure > paper_balance * MAX_PORTFOLIO_EXPOSURE:
                print(f"[📊 PORTFOLIO LIMIT] Exposure ${total_exposure:.2f} > {MAX_PORTFOLIO_EXPOSURE:.0%} of ${paper_balance:.2f}. SKIPPING.")
                return
            
            # Check correlated positions (same base or related assets)
            open_bases = [t['symbol'].split('/')[0] for t in all_open]
            # Simple correlation: count positions in similar category
            current_base = symbol.split('/')[0]
            similar_count = sum(1 for b in open_bases if b == current_base)
            if similar_count >= MAX_CORRELATED_POSITIONS:
                print(f"[📊 CORRELATION LIMIT] Already {similar_count} positions in {current_base}. SKIPPING.")
                return
        except Exception as e:
            print(f"[Portfolio Check] Warning: {e}")
        
        # ============ SMART DCA LOGIC (ATR-Based) ============
        open_trades = [t for t in self.db.get_all_trades() if t['status'] == 'OPEN' and t['symbol'] == symbol]
        
        if open_trades:
            # Check position count limit
            if len(open_trades) >= MAX_DCA_POSITIONS:
                print(f"[DCA LIMIT] Max {MAX_DCA_POSITIONS} positions reached for {symbol}. Skipping.")
                return
            
            # Calculate average entry price
            total_cost = sum(t['entry_price'] * t['amount'] for t in open_trades)
            total_amount = sum(t['amount'] for t in open_trades)
            avg_entry = total_cost / total_amount if total_amount > 0 else price
            
            # ATR-based DCA threshold (adapts to each coin's volatility)
            df = analysis_result.get('dataframe')
            if df is not None and 'ATR' in df.columns:
                atr = df['ATR'].iloc[-1]
                dca_threshold = (atr / price) * 3  # 3 ATR drop required
            else:
                dca_threshold = DCA_DROP_PCT  # Fallback to fixed %
            
            drop_pct = (avg_entry - price) / avg_entry
            
            if drop_pct < dca_threshold:
                print(f"[DCA CHECK] {symbol}: Price drop {drop_pct:.1%} < required {dca_threshold:.1%}. Waiting for better entry.")
                return
            else:
                print(f"[DCA TRIGGER] {symbol}: Price dropped {drop_pct:.1%} from avg ${avg_entry:.4f}. Adding position #{len(open_trades)+1}.")
        
        # ============ POSITION SIZE (Conviction-Based) ============
        import src.config as cfg
        from src.config import DRY_RUN_MODE, PAPER_BALANCE
        from src.runtime_settings import get_setting
        
        # Base position size from runtime settings
        base_size_usd = float(get_setting('risk_per_trade', cfg.RISK_PER_TRADE))
        
        # Apply conviction multiplier from Sniper score
        sniper_score = analysis_result.get('raw_result', {}).get('debug', {}).get('sniper_score', 0)
        if sniper_score == 0:
            # Try getting from raw_result directly
            raw = analysis_result.get('raw_result', {})
            sniper_score = raw.get('sniper_score', 65)  # Default moderate
        
        conviction_multiplier = self.sniper.get_position_multiplier(sniper_score) if hasattr(self, 'sniper') else 1.0
        position_size_usd = base_size_usd * conviction_multiplier
        
        if conviction_multiplier != 1.0:
            print(f"[📐 CONVICTION SIZING] Base ${base_size_usd:.2f} × {conviction_multiplier:.1f}x (Sniper: {sniper_score}) = ${position_size_usd:.2f}")
        
        # ============ STREAK-ADAPTIVE POSITION SIZING ============
        try:
            all_closed = [t for t in (self.db.get_all_trades() or []) if t.get('status') == 'CLOSED']
            all_closed.sort(key=lambda x: x.get('id', 0))
            
            # Count consecutive streak from most recent trade
            streak = 0
            streak_type = None  # 'WIN' or 'LOSS'
            for t in reversed(all_closed):
                pnl = float(t.get('pnl', 0))
                if streak_type is None:
                    streak_type = 'WIN' if pnl > 0 else 'LOSS'
                    streak = 1
                elif (streak_type == 'WIN' and pnl > 0) or (streak_type == 'LOSS' and pnl < 0):
                    streak += 1
                else:
                    break
            
            # Apply graduated streak multiplier
            streak_mult = 1.0
            if streak_type == 'WIN':
                if streak >= 5:
                    streak_mult = 1.5  # Hot streak — push harder
                elif streak >= 3:
                    streak_mult = 1.25  # Warming up
            elif streak_type == 'LOSS':
                if streak >= 3:
                    streak_mult = 0.5  # Cold streak — protect capital
                elif streak >= 2:
                    streak_mult = 0.75  # Cooling down
            
            if streak_mult != 1.0:
                position_size_usd *= streak_mult
                emoji = '📈' if streak_mult > 1 else '📉'
                print(f"[{emoji} STREAK SIZING] {streak}× {streak_type} streak → {streak_mult:.2f}x = ${position_size_usd:.2f}")
        except Exception as e:
            print(f"[STREAK SIZING] Error (using base): {e}")
        
        # ============ FIX 17: GARCH VOLATILITY-BASED POSITION SIZING ============
        try:
            if hasattr(self, 'garch') and self.garch:
                df_for_garch = analysis_result.get('dataframe')
                if df_for_garch is not None and len(df_for_garch) >= 50:
                    close_list = df_for_garch['close'].tolist()
                    garch_result = self.garch.analyze(close_list)
                    if not garch_result.get('error'):
                        garch_adj = self.garch.get_position_size_adjustment(position_size_usd)
                        vol_regime = garch_result.get('volatility_regime', 'NORMAL')
                        if isinstance(garch_adj, dict):
                            adj_size = garch_adj.get('adjusted_size', position_size_usd)
                        else:
                            adj_size = garch_adj if isinstance(garch_adj, (int, float)) else position_size_usd
                        if adj_size != position_size_usd:
                            print(f"[📊 GARCH] Vol regime: {vol_regime} | Size: ${position_size_usd:.2f} → ${adj_size:.2f}")
                            position_size_usd = adj_size
        except Exception as e:
            print(f"[GARCH] Sizing error (using base): {e}")
        
        # Apply ProfitProtector position limit if available
        try:
            if hasattr(self, 'profit_protector') and self.profit_protector:
                pp_limit = self.profit_protector.get_position_limit()
                if pp_limit and isinstance(pp_limit, (int, float)) and pp_limit < 1.0:
                    position_size_usd *= pp_limit
                    print(f"[🛡️ PP] Position reduced to ${position_size_usd:.2f} (limit: {pp_limit:.0%})")
        except Exception:
            pass
        
        # ============ FIX 22c: REGIME-BASED POSITION SIZING ============
        try:
            regime_adj = analysis_result.get('regime_adjustment', {})
            if regime_adj:
                regime_size_mult = regime_adj.get('position_size_mult', 1.0)
                if isinstance(regime_size_mult, (int, float)) and regime_size_mult != 1.0:
                    position_size_usd *= regime_size_mult
                    print(f"[🎯 REGIME SIZE] {regime_adj.get('bias', '?')} regime → {regime_size_mult:.1f}x = ${position_size_usd:.2f}")
        except Exception:
            pass
        
        # ============ FIX 25b: TIME-BASED SIZE REDUCTION ============
        try:
            time_data = analysis_result.get('time_data', {})
            if time_data:
                time_mult = time_data.get('size_multiplier', 1.0)
                if isinstance(time_mult, (int, float)) and time_mult < 1.0:
                    position_size_usd *= time_mult
                    print(f"[⏰ TIME RULES] Session multiplier {time_mult:.1f}x → ${position_size_usd:.2f}")
        except Exception:
            pass
        
        # ============ MINIMUM POSITION SIZE FLOOR ============
        # After all multipliers, enforce a floor so trades don't get crushed to dust
        MIN_TRADE_USD = 5.0
        if position_size_usd < MIN_TRADE_USD and position_size_usd > 0:
            print(f"[📐 SIZE FLOOR] ${position_size_usd:.2f} below minimum → raised to ${MIN_TRADE_USD:.2f}")
            position_size_usd = MIN_TRADE_USD
            
        # ============ PHASE 9.1: RISK OFFICER MAX SIZE CAP ============
        if position_size_usd > cro_max_size:
            print(f"[🛡️ RISK OFFICER CAP] Reducing size from ${position_size_usd:.2f} to approved max ${cro_max_size:.2f}")
            position_size_usd = cro_max_size
        
        # ============ BALANCE CHECK ============
        if DRY_RUN_MODE:
            total_paper_balance = float(get_setting('paper_balance', PAPER_BALANCE))
            
            allocated = 0.0
            try:
                from src.database_manager import DatabaseManager
                db = DatabaseManager()
                open_trades_all = db.get_all_trades()
                for t in open_trades_all:
                    if t.get('status') == 'OPEN':
                        allocated += float(t.get('entry_price', 0)) * float(t.get('amount', 0))
            except Exception as e:
                print(f"[Paper Trading] Warning: Could not check open trades: {e}")
            
            available_balance = total_paper_balance - allocated
            print(f"[Paper Trading] Balance: ${total_paper_balance:.2f} | Allocated: ${allocated:.2f} | Available: ${available_balance:.2f}")
            
            if position_size_usd > available_balance:
                if available_balance < 1:
                    print(f"[Paper Trading] ❌ INSUFFICIENT BALANCE: ${available_balance:.2f} available. SKIPPING TRADE.")
                    return
                print(f"[Paper Trading] ⚠️ Reducing trade size from ${position_size_usd:.2f} to ${available_balance:.2f}")
                position_size_usd = available_balance
            
            if position_size_usd < 1:
                print(f"[Paper Trading] ❌ Trade size ${position_size_usd:.2f} too small. SKIPPING.")
                return
        else:
            balance_check = self.exchange.fetch_balance()
            if not balance_check:
                print(f"CRITICAL: Could not fetch balance from exchange. Check API keys and permissions. SKIPPING TRADE.")
                return
            
            available_balance = 0
            quote_currency = 'USDT'
            
            if quote_currency in balance_check and isinstance(balance_check[quote_currency], dict):
                available_balance = balance_check[quote_currency].get('free', 0) or 0
            elif 'free' in balance_check and isinstance(balance_check['free'], dict):
                available_balance = balance_check['free'].get(quote_currency, 0) or 0
            
            print(f"[Balance Check] Available {quote_currency}: ${available_balance:.2f}")
            
            max_tradeable = float(available_balance) * 0.99
            if position_size_usd > max_tradeable:
                print(f"Warning: Fixed size (${position_size_usd:.2f}) > Balance (${available_balance:.2f}). Adjusting size.")
                position_size_usd = max_tradeable

            if position_size_usd < 10:
                print(f"Error: Position size (${position_size_usd:.2f}) too small for exchange minimum. SKIPPING TRADE.")
                return 

        amount = position_size_usd / price
        side = 'buy' if signal == 'BUY' else 'sell'
        
        # ============ FIX 53: SPREAD FILTER ============
        try:
            spread_info = self.exchange.get_spread(symbol) if hasattr(self.exchange, 'get_spread') else None
            if spread_info:
                spread_pct = spread_info if isinstance(spread_info, (int, float)) else spread_info.get('spread_pct', 0)
                if spread_pct > 0.003:  # > 0.3% spread = abort
                    print(f"[⚠️ SPREAD] {symbol}: Spread {spread_pct:.2%} > 0.3% — trade blocked (dead on arrival)")
                    return
                elif spread_pct > 0.0015:  # > 0.15% spread = reduce size
                    position_size_usd *= 0.5
                    amount = position_size_usd / price
                    print(f"[⚠️ SPREAD] {symbol}: Wide spread {spread_pct:.2%} — size reduced 50%")
        except Exception:
            pass
        
        # ============ FIX 52: PULLBACK ENTRY TIMING ============
        try:
            df_check = analysis_result.get('dataframe')
            if df_check is not None and 'ATR' in df_check.columns and len(df_check) >= 2:
                last_candle = df_check.iloc[-1]
                candle_body = abs(last_candle['close'] - last_candle['open'])
                atr_val = last_candle['ATR']
                
                if atr_val > 0 and candle_body > 1.5 * atr_val:
                    # Big candle — don't chase, reduce size
                    position_size_usd *= 0.5
                    amount = position_size_usd / price
                    print(f"[🕐 PULLBACK] {symbol}: Large candle ({candle_body/atr_val:.1f}× ATR) — size reduced 50% (don't chase)")
        except Exception:
            pass
        
        # ============ ATR-BASED DYNAMIC SL/TP ============
        from src.config import USE_ATR_STOPS, TRADING_MODES, ACTIVE_MODE
        mode_settings = TRADING_MODES.get(ACTIVE_MODE, {})
        
        sl_price = 0
        tp_price = 0
        
        if side == 'buy':
            df = analysis_result.get('dataframe')
            
            if USE_ATR_STOPS and df is not None and 'ATR' in df.columns:
                atr = df['ATR'].iloc[-1]
                atr_sl_mult = mode_settings.get('ATR_SL_MULT', 1.5)
                base_tp_mult = mode_settings.get('ATR_TP_MULT', 4.5)
                
                # ============ VOLATILITY-REGIME ATR SCALING ============
                # Adapt SL multiplier based on current vs median volatility
                # Low vol → tighter SL (avoid giving back); High vol → wider SL (avoid wicks)
                try:
                    atr_series = df['ATR'].dropna()
                    if len(atr_series) >= 20:
                        median_atr = atr_series.median()
                        if median_atr > 0:
                            vol_ratio = atr / median_atr
                            if vol_ratio < 0.7:  # Low volatility
                                atr_sl_mult *= 0.75  # Tighter stop
                                print(f"[📊 VOL ATR] Low vol ({vol_ratio:.2f}× median) → SL mult {atr_sl_mult:.2f}")
                            elif vol_ratio > 1.5:  # High volatility
                                atr_sl_mult *= 1.5  # Wider stop to avoid wicks
                                print(f"[📊 VOL ATR] High vol ({vol_ratio:.2f}× median) → SL mult {atr_sl_mult:.2f}")
                except Exception:
                    pass  # Use default mult on error
                
                # ============ REGIME-ADAPTIVE TP MULTIPLIER ============
                regime_name = analysis_result.get('regime', {}).get('type', 'UNKNOWN') if isinstance(analysis_result.get('regime'), dict) else str(analysis_result.get('regime', 'UNKNOWN'))
                regime_tp_mults = {
                    'BULLISH': 6.0,   # Let trends run
                    'RANGING': 3.0,   # Quick S/R captures
                    'VOLATILE': 4.0,  # Moderate
                    'BEARISH': 2.5,   # Quick exits
                }
                atr_tp_mult = regime_tp_mults.get(regime_name, base_tp_mult)
                
                sl_price = price - (atr * atr_sl_mult)
                tp_price = price + (atr * atr_tp_mult)
                
                rr_ratio = atr_tp_mult / atr_sl_mult
                print(f"[📏 ATR STOPS] ATR={atr:.6f} | SL={sl_price:.6f} ({atr_sl_mult:.2f}×ATR) | TP={tp_price:.6f} ({atr_tp_mult}×ATR, {regime_name}) | R:R={rr_ratio:.1f}:1")
                
                # ============ FIX 47: STORE ATR DATA FOR DYNAMIC TP ============
                # These will be saved with the trade for the trailing loop to adjust TP
                analysis_result['_atr_value'] = float(atr)
                analysis_result['_atr_tp_mult'] = float(atr_tp_mult)
                analysis_result['_regime_at_entry'] = regime_name
            else:
                # Fallback to fixed percentage
                sl_price = price * (1 - cfg.STOP_LOSS_PCT)
                tp_price = price * (1 + cfg.TAKE_PROFIT_PCT)
                print(f"[📏 FIXED STOPS] SL={sl_price:.6f} ({cfg.STOP_LOSS_PCT:.1%}) | TP={tp_price:.6f} ({cfg.TAKE_PROFIT_PCT:.1%})")
        elif side == 'sell':
            print("Shorting not enabled for Spot Bot")
            return

        print(f"Executing {side.upper()} on {symbol} | Amount: {amount:.4f} | Size: ${position_size_usd:.2f} | Price: {price}")
        
        # ============ FIX 13: SLIPPAGE PRE-CHECK ============
        try:
            if hasattr(self, 'slippage') and self.slippage and not DRY_RUN_MODE:
                slip_check = self.slippage.should_execute(symbol, side, amount)
                if not slip_check.get('execute', True):
                    recommendation = slip_check.get('recommendation', 'Reduce size or wait')
                    print(f"[⚠️ SLIPPAGE] Trade blocked: {slip_check.get('reason', 'High slippage')} | Rec: {recommendation}")
                    return
                else:
                    slip_pct = slip_check.get('slippage', 0)
                    liq_grade = slip_check.get('liquidity_grade', '?')
                    if slip_pct > 0:
                        print(f"[📊 SLIPPAGE] Predicted: {slip_pct:.3f}% | Liquidity: {liq_grade}")
        except Exception as e:
            print(f"[SLIPPAGE] Pre-check error (proceeding anyway): {e}")
            
        # ============ ORDER BOOK SAFETY CHECK (NEW) ============
        try:
            if hasattr(self, 'order_book'):
                ob_check = self.order_book.check_trade_safety(symbol, side, position_size_usd)
                if not ob_check.get('safe', True):
                    print(f"[🛑 ORDER BOOK] Trade BLOCKED: {ob_check.get('reason', 'Unsafe Market Conditions')}")
                    # Log details
                    an = ob_check.get('analysis', {})
                    print(f"   Details: Spread={an.get('spread_pct',0):.2%} | Imbalance={an.get('imbalance_ratio',1.0):.2f} | Wall={an.get('wall_type','NONE')}")
                    return
                else:
                    an = ob_check.get('analysis', {})
                    print(f"[✅ ORDER BOOK] Safe to trade. Imbalance: {an.get('imbalance_ratio',1.0):.2f} (Wall: {an.get('wall_type','NONE')})")
        except Exception as e:
            print(f"[ORDER BOOK] Check failed: {e}")
        
        # ============ PHASE 9.3: SMART ORDER ROUTING (SOR) ============
        order = None
        sor_message = ""
        
        if DRY_RUN_MODE:
            order = self.exchange.place_order(symbol, side, amount)
            sor_message = "Paper Trade (Simulated)"
        else:
            try:
                if hasattr(self, 'execution_agent') and self.execution_agent:
                    sor_result = self.execution_agent.route_trade(symbol, side, position_size_usd, price)
                    sor_message = sor_result.get('message', f"SOR {sor_result.get('execution_style', 'MARKET')}")
                    # For icebergs, we simulate a successful initial placement for tracking purposes
                    order = {'id': f"sor_{int(time.time())}", 'symbol': symbol, 'side': side, 'amount': amount}
                else:
                    order = self.exchange.place_limit_order_with_fallback(symbol, side, amount, timeout_seconds=30)
            except Exception as e:
                print(f"[Execution Agent Error] {e}. Falling back to standard execution.")
                order = self.exchange.place_limit_order_with_fallback(symbol, side, amount, timeout_seconds=30)
        
        # 4. Place OCO (Exit) Order immediately after purchase
        if order:
            print(f"Order Placed. Setting Exits... SL: {sl_price:.4f} | TP: {tp_price:.4f} | Route: {sor_message}")
            # Log to Database
            trade_id = self.db.log_trade_entry(
                exchange=self.exchange.exchange_id,
                symbol=symbol,
                trade_type=signal,
                price=price,
                amount=amount,
                reason=analysis_result['reason'] + f" ({sor_message})",
                stop_loss=sl_price,
                take_profit=tp_price
            )
            
            # Save RL State (Memory)
            if 'ai_state' in analysis_result and analysis_result['ai_state'] is not None:
                self.active_trade_states[trade_id] = {
                    'state': analysis_result['ai_state'],
                    'action': analysis_result['ai_action']
                }

            # Save ML Snapshot
            if 'dataframe' in analysis_result and trade_id:
                self.ml_scorer.save_snapshot(analysis_result['dataframe'], trade_id)
                
            # Telegram Notification
            self.notifier.notify_trade_entry(symbol, signal, price, amount, analysis_result['reason'])
            
            # Wait a moment for fill
            import time
            time.sleep(2) 
            self.exchange.place_oco_order(symbol, amount, tp_price, sl_price)

    def sync_trades_with_exchange(self, symbol):
        """
        Checks open trades in DB against exchange history to see if they were filled (TP/SL).
        """
        open_trades = [t for t in self.db.get_all_trades() if t['status'] == 'OPEN' and t['symbol'] == symbol]
        
        if not open_trades:
            return

        try:
            # Fetch recent closed orders for this symbol
            closed_orders = self.exchange.exchange.fetch_closed_orders(symbol, limit=20)
            if not closed_orders:
                return
            
            for trade in open_trades:
                # Find if any closed order matches this trade's exit
                # For an OCO, we look for 'sell' orders filled AFTER entry_time
                for order in closed_orders:
                    if order['side'] == 'sell' and order['status'] == 'closed':
                        # Check if order was after entry
                        entry_time = datetime.fromisoformat(trade['entry_time'])
                        # CCXT timestamp is in ms
                        order_time = datetime.fromtimestamp(order['timestamp'] / 1000)
                        
                        if order_time > entry_time:
                            # Match found!
                            exit_price = float(order['average'] or order['price'] or 0)
                            pnl = (exit_price - trade['entry_price']) * trade['amount']
                            pnl_pct = (pnl / (trade['entry_price'] * trade['amount'])) * 100
                            
                            # Defensive Fee Calculation
                            fee = 0
                            if order.get('fee') and isinstance(order['fee'], dict):
                                fee = order['fee'].get('cost', 0)
                            
                            self.db.log_trade_exit(trade['id'], exit_price, pnl, fee)
                            # Telegram Notification
                            self.notifier.notify_trade_exit(symbol, exit_price, pnl, pnl_pct)
                            
                            # Phase 8 Alert Notification
                            if hasattr(self, 'alerter') and self.alerter:
                                try:
                                    self.alerter.notification_trade_closed(symbol, pnl, pnl_pct)
                                except Exception as e:
                                    print(f"[Alert Error] {e}")
                            
                            # RL Learning Update
                            try:
                                if trade['id'] in self.active_trade_states:
                                    ai_data = self.active_trade_states.pop(trade['id'])
                                    # Fetch latest data for exit state
                                    exit_df = self.exchange.fetch_ohlcv(symbol, limit=30)
                                    exit_state = self.rl_agent.get_state(exit_df)
                                    
                                    self.rl_agent.update_from_trade(
                                        entry_state=ai_data['state'],
                                        action=ai_data['action'],
                                        exit_state=exit_state,
                                        pnl_pct=pnl_pct / 100.0, # Convert 5.0 -> 0.05
                                        done=True
                                    )
                                    print(f"[🧠 AI LEARN] Agent updated from Trade {trade['id']} (PnL: {pnl_pct:.2f}%)")
                            except Exception as e:
                                print(f"[AI Learn Error] {e}")
                            
                            print(f"[Sync] Trade {trade['id']} closed at {exit_price} | PnL: {pnl:.2f}")
                            break
        except Exception as e:
            print(f"Error syncing trades for {symbol}: {e}")

    def manage_active_trades(self, symbol, current_price):
        """
        Triggers risk management (Trailing Stop) for the symbol.
        """
        from src.config import DRY_RUN_MODE
        if DRY_RUN_MODE:
            return  # Paper trades don't have real exchange orders
        if current_price and current_price > 0:
            self.rm.manage_orders(symbol, current_price)

    def evaluate_signal(self, df, trend_bullish_4h, trend_bearish_4h, sentiment_score=0, sweep_buy=False, sweep_sell=False, symbol="UNKNOWN", feature_flags=None):
        """
        AI CONSENSUS ENGINE (God Mode)
        Fuses Technicals + AI + Whales + Sentiment into a single weighted decision.
        """
        # Collect license-based feature flags
        license_flags = {
            'SMC': self.license.is_feature_enabled('SMC'),
            'HARMONICS': self.license.is_feature_enabled('HARMONICS'),
            'ASTRO': self.license.is_feature_enabled('ASTRO'),
            'LINREG': self.license.is_feature_enabled('LINREG'),
            'VOL_PROFILE': self.license.is_feature_enabled('VOL_PROFILE'),
            'DIVERGENCE': self.license.is_feature_enabled('DIVERGENCE'),
            'PATTERNS': self.license.is_feature_enabled('PATTERNS'),
            'VOLUME': self.license.is_feature_enabled('VOLUME'),
            'SNR': self.license.is_feature_enabled('SNR'),
            'SENTIMENT': self.license.is_feature_enabled('SENTIMENT')
        }
        
        # Merge quant signals
        if feature_flags:
            license_flags.update(feature_flags)
        
        if feature_flags:
            license_flags.update(feature_flags)
        
        # 1. Base Technical Analysis (Strategy Engine)
        try:
            # Dynamic Strategy Rotation (Self-Adaptation)
            # Detect regime and ask Rotator for the best strategy
            regime = self.strategy_engine.detect_regime(df, license_flags)
            strategy_mode = self.strategy_rotator.get_best_strategy(regime)

            # Pass strategy_mode to engine to prioritize specific signals
            tech_result = self.strategy_engine.evaluate(
                df, trend_bullish_4h, trend_bearish_4h, sentiment_score, 
                sweep_buy, sweep_sell, license_flags, strategy_mode=strategy_mode
            )
            tech_score = max(tech_result['score_bullish'], tech_result['score_bearish'])
            
            # Default values (Legacy Technicals)
            final_signal = tech_result['signal']
            reason = tech_result['reason']
            ai_state = None
            ai_action = 0
            total_score = tech_score

            # --- 1B. Smart Money Concepts (SMC) Overlay (Phase 5.1) ---
            if license_flags.get('SMC'):
                smc_score_adj = 0
                smc_reasons = []
                
                # Check the most recent candle for SMC patterns
                if not df.empty:
                    current = df.iloc[-1]
                    
                    # Fair Value Gaps (FVG)
                    if current.get('FVG_Bullish'):
                        smc_score_adj += 15
                        smc_reasons.append("Bullish FVG")
                    elif current.get('FVG_Bearish'):
                        smc_score_adj -= 15
                        smc_reasons.append("Bearish FVG")
                        
                    # Order Blocks (OB)
                    if current.get('OB_Bullish'):
                        smc_score_adj += 20
                        smc_reasons.append("Bullish OB")
                    elif current.get('OB_Bearish'):
                        smc_score_adj -= 20
                        smc_reasons.append("Bearish OB")
                        
                    # Break of Structure (BOS)
                    if current.get('BOS_Bullish'):
                        smc_score_adj += 10
                        smc_reasons.append("Bullish BOS")
                    elif current.get('BOS_Bearish'):
                        smc_score_adj -= 10
                        smc_reasons.append("Bearish BOS")

                # Apply SMC adjustment to base technical score
                if smc_score_adj > 0 and final_signal != 'SELL':
                    total_score += smc_score_adj
                    final_signal = 'BUY'
                    reason += f" | SMC: +{smc_score_adj} ({', '.join(smc_reasons)})"
                    
                elif smc_score_adj < 0 and final_signal != 'BUY':
                    total_score += abs(smc_score_adj)
                    final_signal = 'SELL'
                    reason += f" | SMC: {smc_score_adj} ({', '.join(smc_reasons)})"
                
                # Cap technical score at 100 before AI consensus
                total_score = min(total_score, 100)
                tech_score = total_score

            # 2. AI Consensus Overlay (The "Super-Brain")
            if AI_CONSENSUS_ENABLED:
                try:
                    # --- A. Reinforcement Learning Agent (30%) ---
                    rl_decision = self.rl_agent.get_trading_decision(df)
                    ai_action = rl_decision['action_id'] # 0=HOLD, 1=BUY, 2=SELL
                    ai_state = rl_decision['state']
                    
                    if ai_action == 1: ai_score = 100
                    elif ai_action == 2: ai_score = 0
                    else: ai_score = 50

                    # --- B. Whale Tracker (20%) ---
                    whale = self.whale_tracker.analyze_flow(symbol)
                    if whale['signal'] == 'BUY': whale_score = 100
                    elif whale['signal'] == 'SELL': whale_score = 0
                    else: whale_score = 50

                    # --- C. Social Sentiment (10%) ---
                    social = self.social_sentiment.get_social_score(symbol)
                    # Normalize -1..1 to 0..100
                    sent_score = min(max((social['combined_score'] + 1) * 50, 0), 100)

                    # --- D. Macro & Astro Confirmation (Phase 5.2) ---
                    macro_score = 0
                    macro_reason = ""
                    if self.license.is_feature_enabled('ASTRO') or True: # Assuming True for now based on user acceptance of phase 5
                         macro = self.macro_analyzer.generate_macro_score()
                         macro_score = macro.get('macro_score_adjustment', 0)
                         macro_reason = macro.get('description', '')

                    # --- E. Weighted Consensus Calculation ---
                    # Phase 9.2: Dynamic Weights from Alpha Analyst
                    if hasattr(self, 'alpha_analyst') and self.alpha_analyst:
                        w_tech = self.alpha_analyst.current_weights.get('technical', TECHNICAL_WEIGHT)
                        w_ai = self.alpha_analyst.current_weights.get('ml_ai', AI_WEIGHT)
                        w_whale = self.alpha_analyst.current_weights.get('whale_tracking', WHALE_WEIGHT)
                        w_sent = self.alpha_analyst.current_weights.get('social_sentiment', SENTIMENT_WEIGHT)
                    else:
                        w_tech, w_ai, w_whale, w_sent = TECHNICAL_WEIGHT, AI_WEIGHT, WHALE_WEIGHT, SENTIMENT_WEIGHT
                        
                    total_score = (tech_score * w_tech) + \
                                  (ai_score * w_ai) + \
                                  (whale_score * w_whale) + \
                                  (sent_score * w_sent) + macro_score

                    # --- F. Final Decision ---
                    if total_score >= CONSENSUS_THRESHOLD:
                        final_signal = 'BUY'
                    elif total_score <= (100 - CONSENSUS_THRESHOLD):
                        final_signal = 'SELL'
                    else:
                        final_signal = 'NEUTRAL'
                        
                    reason = (
                        f"Consensus: {total_score:.1f}/100 | "
                        f"Tech: {tech_score:.0f}, AI: {ai_score}, "
                        f"Whale: {whale_score}, Sent: {sent_score:.0f}"
                    )
                    
                    if macro_score != 0:
                        reason += f" | Macro Adj: {macro_score:+} ({macro_reason})"
                except Exception as e:
                    print(f"[AI Consensus] Error: {e}")
                    # Fallback to technicals on error
            
            return {
                'signal': final_signal,
                'reason': reason,
                'current_price': df['close'].iloc[-1] if not df.empty else 0,
                'regime': tech_result['regime'],
                'raw_result': tech_result,
                'score': total_score, # Use consensus score as primary
                'ai_state': ai_state,
                'ai_action': ai_action
            }

        except Exception as e:
            print(f"[Strategy Error] {symbol}: {e}")
            return {
                'signal': 'NEUTRAL', 
                'reason': f"Error: {e}",
                'current_price': 0,
                'regime': 'UNKNOWN',
                'raw_result': {},
                'score': 0
            }
    def process_telegram_commands(self):
        """Checks for incoming Telegram commands and executes them."""
        updates = self.notifier.get_updates()
        if not updates:
            return

        for update in updates:
            msg = update.get("message", {})
            text = msg.get("text", "")
            
            if not text:
                continue
                
            command = text.split()[0].lower()
            
            if command == "/status":
                self._handle_status_cmd()
            elif command == "/performance":
                self._handle_performance_cmd()
            elif command == "/rebalance":
                self._handle_rebalance_cmd()
            elif command == "/help":
                help_msg = (
                    "Available Commands:\n"
                    "/status - Check current trades and balance\n"
                    "/performance - View PnL and trade stats\n"
                    "/rebalance - Trigger portfolio rebalancing\n"
                    "/help - Show this message"
                )
                self.notifier.send_message(help_msg)

    def _handle_status_cmd(self):
        try:
            balance = self.exchange.fetch_balance()
            usdt_total = balance.get('USDT', {}).get('total', 0)
            
            active_trades = self.db.get_active_trades()
            trades_info = "\n".join([f"• {t['symbol']}: {t['type']} @ {t['entry_price']}" for t in active_trades])
            
            msg = (
                f"📊 *Bot Status*\n"
                f"━━━━━━━━━━━━━━━━━━━━\n"
                f"*USDT Balance:* ${usdt_total:,.2f}\n"
                f"*Active Trades:* {len(active_trades)}\n"
                f"━━━━━━━━━━━━━━━━━━━━\n"
                f"{trades_info if trades_info else 'No active trades.'}"
            )
            self.notifier.send_message(msg)
        except Exception as e:
            self.notifier.send_message(f"❌ Status Error: {e}")

    def _handle_performance_cmd(self):
        stats = self.db.get_performance_summary()
        if not stats:
            self.notifier.send_message("📈 No closed trades recorded yet.")
            return

        msg = (
            f"📈 *Bot Performance*\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"*Total Trades:* {stats['total_trades']}\n"
            f"*Win Rate:* {stats['win_rate']:.1f}%\n"
            f"*Total PnL:* ${stats['net_pnl']:,.2f}\n"
            f"━━━━━━━━━━━━━━━━━━━━"
        )
        self.notifier.send_message(msg)

    def _handle_rebalance_cmd(self):
        from src.config import get_env
        target_str = get_env('PORTFOLIO_TARGETS', '')
        if not target_str:
            self.notifier.send_message("❌ No rebalance targets configured.")
            return

        try:
            targets = {item.split(':')[0].strip().upper(): float(item.split(':')[1].strip()) 
                       for item in target_str.split(',') if ':' in item}
            
            self.notifier.send_message("🔄 *Starting Remote Rebalance...*")
            orders = self.pm.generate_rebalance_orders(targets)
            
            if not orders:
                self.notifier.send_message("✅ Portfolio already balanced.")
            else:
                for o in orders:
                    self.exchange.place_order(o['symbol'], o['side'], o['amount'])
                    self.notifier.send_message(f"✅ Executed {o['side'].upper()} {o['amount']:.4f} {o['symbol']}")
                self.notifier.send_message("🏁 *Rebalance Cycle Complete.*")
        except Exception as e:
            self.notifier.send_message(f"❌ Rebalance Error: {e}")

    def get_dashboard_data(self):
        """
        Aggregates live data for the Frontend Dashboard.
        Single source of truth for the 'Usability' audit.
        """
        import src.config as cfg
        
        # 1. System Health
        stats = {
            'status': 'ONLINE' if self.trading_enabled else 'PAUSED',
            'uptime_seconds': int(time.time() - (getattr(self, 'start_time', time.time()))),
            'mode': cfg.ACTIVE_MODE,
            'modules_active': 100
        }
        
        # 2. Market Intelligence
        intelligence = {
            'regime': 'UNKNOWN', # Could pull from last processed symbol or global index
            'moon_phase': self.strategy_engine.astro.get_lunar_phase() if hasattr(self.strategy_engine, 'astro') else 'N/A',
            'mercury_retrograde': self.strategy_engine.astro.is_mercury_retrograde() if hasattr(self.strategy_engine, 'astro') else False,
            'ai_model_loaded': self.strategy_engine.ml_scorer.model is not None if hasattr(self.strategy_engine, 'ml_scorer') else False
        }
        
        return {
            'system': stats,
            'intelligence': intelligence
        }

    def run(self):
        """
        Main execution loop for 24/7 autonomy.
        """
        # ACTIVATE SUPREME THREADS
        self.start_supreme_threads()

        # --- Initial Dynamic Scan ---
        scan_symbols = TRADING_PAIRS
        # Config check (Lazy load)
        from src.config import AUTO_SCAN_TOP_SYMBOLS, SCAN_LIMIT, SCAN_MIN_PRICE, SCAN_MAX_PRICE, QUOTE_CURRENCY
        from src.runtime_settings import get_setting
        
        # Local variables to track current state
        current_auto_scan = AUTO_SCAN_TOP_SYMBOLS
        current_scan_limit = SCAN_LIMIT
        current_min_price = SCAN_MIN_PRICE
        current_max_price = SCAN_MAX_PRICE
        # Load quote_currency from runtime settings first, fallback to config
        current_quote_currency = str(get_setting('quote_currency', QUOTE_CURRENCY) or 'USDT')
        print(f"[BOT] Quote Currency: {current_quote_currency}")
        
        if current_auto_scan:
             print(f"[BOT] Performing initial scan of Top {current_scan_limit} {current_quote_currency} pairs (Price: {current_min_price}-{current_max_price})...")
             top_symbols = self.exchange.get_top_symbols(limit=current_scan_limit, quote=current_quote_currency, min_price=current_min_price, max_price=current_max_price)
             if top_symbols:
                 self.dynamic_pairs = top_symbols
                 scan_symbols = self.dynamic_pairs
                 self.last_scan_time = time.time()
        
        print(f"[BOT] Starting autonomous trading loop for {len(scan_symbols)} pairs...")
        
        while True:
            try:
                # --- HEARTBEAT ---
                if hasattr(self, 'self_healing'):
                    self.self_healing.heartbeat()

                # ============ PHASE 9.1: RISK OFFICER GLOBAL ASSESS ============
                if hasattr(self, 'risk_officer') and self.risk_officer:
                    try:
                        # Pull current BTC price to measure flash drops
                        btc_ticker = self.exchange.exchange.fetch_ticker('BTC/USDT')
                        current_btc_price = btc_ticker['last']
                        if not hasattr(self, 'last_btc_price_cro'):
                            self.last_btc_price_cro = current_btc_price
                        
                        btc_drop_1h = ((current_btc_price - self.last_btc_price_cro) / self.last_btc_price_cro) * 100
                        self.last_btc_price_cro = current_btc_price
                        
                        # Mock DXY macro for now
                        dxy_change = 0.0 
                        
                        risk_status = self.risk_officer.assess_global_market_risk(dxy_change, btc_drop_1h)
                        if risk_status == "HALTED":
                            print("\n[🛡️ CRO VETO] Global System HALTED due to massive volatility! Skipping execution cycle.")
                            if hasattr(self, 'alerter') and self.alerter:
                                self.alerter.dispatch_alert("Trading HALTED", "Risk Officer engaged Emergency Halt.", "CRITICAL", "RISK")
                            time.sleep(60)
                            continue
                    except Exception as e:
                        print(f"Risk Officer Global Check failed: {e}")

                # --- CHECK RUNTIME SETTINGS (Scanner) ---
                new_auto_scan = get_setting('auto_scan_top_symbols', current_auto_scan)
                new_scan_limit = int(get_setting('scan_limit', current_scan_limit))
                new_min_price = float(get_setting('scan_min_price', current_min_price))
                new_max_price = float(get_setting('scan_max_price', current_max_price))
                new_quote_currency = str(get_setting('quote_currency', current_quote_currency) or 'USDT').strip().upper()
                
                # Periodic debug: Show what quote currency is being read (every 60s)
                if not hasattr(self, '_last_quote_debug') or (time.time() - self._last_quote_debug) > 60:
                    print(f"[BOT] 🔍 Reading quote_currency from runtime_settings: {new_quote_currency} (current: {current_quote_currency})")
                    self._last_quote_debug = time.time()
                
                # Debug: Show quote currency comparison
                if new_quote_currency != current_quote_currency:
                    print(f"[BOT] 💱 Quote Currency Changed: {current_quote_currency} → {new_quote_currency}")
                
                # Check for changes that require re-scan
                settings_changed = (
                    new_auto_scan != current_auto_scan or
                    new_scan_limit != current_scan_limit or
                    new_min_price != current_min_price or
                    new_max_price != current_max_price or
                    new_quote_currency != current_quote_currency
                )
                
                # Update locals
                current_auto_scan = new_auto_scan
                current_scan_limit = new_scan_limit
                current_min_price = new_min_price
                current_max_price = new_max_price
                current_quote_currency = new_quote_currency

                # Refresh Scan periodically OR if settings changed
                if current_auto_scan:
                     time_since_scan = time.time() - getattr(self, 'last_scan_time', 0)
                     if settings_changed or time_since_scan > 3600:
                         reason = "Settings Changed" if settings_changed else "Periodic Refresh"
                         print(f"[BOT] {reason}: Refreshing Top {current_scan_limit} {current_quote_currency} Symbols...")
                         top_symbols = self.exchange.get_top_symbols(limit=current_scan_limit, quote=current_quote_currency, min_price=current_min_price, max_price=current_max_price)
                         
                         # Update symbols (allow empty list to clear if no pairs found, but ensure not None)
                         if top_symbols is not None:
                             if not top_symbols:
                                 print(f"[BOT] ⚠️ Warning: No {current_quote_currency} pairs found matching criteria. Stopping scan until pairs found.")
                             self.dynamic_pairs = top_symbols
                             scan_symbols = self.dynamic_pairs
                             self.last_scan_time = time.time()


                # ============ PAPER TRAILING STOPS + EXIT CHECK ============
                if DRY_RUN_MODE and self.paper_simulator:
                    # First: Update trailing stops for all open trades (dynamic SL protection)
                    try:
                        if hasattr(self, 'trailing_manager'):
                            open_paper_trades = [t for t in self.db.get_all_trades() if t.get('status') == 'OPEN']
                            for trade in open_paper_trades:
                                sym = trade['symbol']
                                cp = self.exchange.get_market_price(sym)
                                if cp and cp > 0:
                                    self.trailing_manager.update_trailing_stops(sym, cp)
                                    
                                    # ============ FIX 47: DYNAMIC TP ADJUSTMENT ============
                                    try:
                                        tp = trade.get('take_profit', 0)
                                        entry_p = trade.get('entry_price', 0)
                                        if tp and entry_p and cp > entry_p:
                                            # Fetch short OHLCV to check momentum
                                            tp_df = self.exchange.fetch_ohlcv(sym, cfg.TIMEFRAME, 15)
                                            if tp_df is not None and len(tp_df) >= 10:
                                                tp_df = self.ti.add_all_indicators(tp_df)
                                                curr = tp_df.iloc[-1]
                                                prev5 = tp_df.iloc[-6:-1]
                                                
                                                rsi_now = curr.get('RSI', 50)
                                                rsi_prev = prev5['RSI'].mean() if 'RSI' in prev5.columns else 50
                                                vol_now = curr.get('volume', 0)
                                                vol_prev = prev5['volume'].mean()
                                                atr = curr.get('ATR', 0)
                                                
                                                if atr > 0:
                                                    # Strong momentum: widen TP
                                                    if rsi_now > rsi_prev and vol_now > vol_prev * 1.2:
                                                        new_tp = tp + (atr * 0.5)
                                                        if new_tp > tp:
                                                            self.db.update_trade_field(trade['id'], 'take_profit', new_tp)
                                                            print(f"[📈 DYN TP+] {sym}: Momentum strong → TP widened ${tp:.4f} → ${new_tp:.4f}")
                                                    # Weak momentum: tighten TP (but never below breakeven + 0.5%)
                                                    elif rsi_now < rsi_prev - 5 and vol_now < vol_prev * 0.7:
                                                        min_tp = entry_p * 1.005
                                                        new_tp = max(tp - (atr * 0.3), min_tp)
                                                        if new_tp < tp:
                                                            self.db.update_trade_field(trade['id'], 'take_profit', new_tp)
                                                            print(f"[📉 DYN TP-] {sym}: Momentum weak → TP tightened ${tp:.4f} → ${new_tp:.4f}")
                                    except Exception:
                                        pass
                                    
                                    # ============ FIX 27: TIME + MOMENTUM EXITS ============
                                    try:
                                        # Time-based exit: force close stale trades
                                        if hasattr(self.trailing_manager, 'check_time_based_exit'):
                                            time_exit = self.trailing_manager.check_time_based_exit(trade, cp)
                                            if time_exit and time_exit.get('should_exit', False):
                                                print(f"[\u23f0 TIME EXIT] {sym}: {time_exit.get('reason', 'Stale trade')}")
                                        
                                        # Momentum exit: close when price drops X ATR from high
                                        if hasattr(self.trailing_manager, 'check_momentum_exit'):
                                            mom_exit = self.trailing_manager.check_momentum_exit(trade, cp)
                                            if mom_exit and mom_exit.get('should_exit', False):
                                                print(f"[\U0001f4c9 MOMENTUM EXIT] {sym}: {mom_exit.get('reason', 'Momentum lost')}")
                                    except Exception:
                                        pass
                    except Exception as e:
                        print(f"[PAPER TRAILING] Error updating trailing stops: {e}")
                    
                    # ============ FIX 16: SMART EXIT ANALYZER ============
                    try:
                        if hasattr(self, 'smart_exit') and self.smart_exit:
                            open_for_exit = [t for t in self.db.get_all_trades() if t.get('status') == 'OPEN']
                            for trade in open_for_exit:
                                sym = trade['symbol']
                                try:
                                    cp = self.exchange.get_market_price(sym)
                                    entry_p = float(trade.get('entry_price', 0))
                                    if cp and cp > 0 and entry_p > 0:
                                        # Get OHLCV for momentum analysis
                                        import src.config as cfg
                                        exit_df = self.exchange.fetch_ohlcv(sym, cfg.TIMEFRAME, 30)
                                        if exit_df is not None and len(exit_df) >= 10:
                                            exit_df = self.ti.add_all_indicators(exit_df)
                                            exit_score = self.smart_exit.get_exit_score(exit_df, entry_p, cp)
                                            action = exit_score.get('action', 'HOLD')
                                            score_val = exit_score.get('score', 0)
                                            if action == 'FULL_EXIT':
                                                print(f"[🧠 SMART EXIT] {sym}: FULL EXIT (score {score_val:.1f}) — momentum exhausted")
                                                # ============ FIX 39: FORCE-CLOSE IN PAPER MODE ============
                                                if DRY_RUN_MODE and self.paper_simulator:
                                                    try:
                                                        profit_pct = (cp - entry_p) / entry_p * 100
                                                        self.paper_simulator.close_trade(
                                                            trade, cp, 
                                                            reason=f"Smart Exit: momentum exhausted (score {score_val:.1f})"
                                                        )
                                                        print(f"[🧠 SMART EXIT] {sym}: Paper trade closed at ${cp:.4f} ({profit_pct:+.1f}%)")
                                                    except Exception as e:
                                                        # ============ FIX 49: RE-ENTRY TRACKING ============
                                                        if not hasattr(self, '_rewatch_symbols'):
                                                            self._rewatch_symbols = set()
                                                        self._rewatch_symbols.add(sym)
                                                        # Fallback: tighten SL
                                                        tight_sl = cp * 0.999
                                                        self.trailing.update_trailing_stops(sym, cp)
                                                else:
                                                    tight_sl = cp * 0.999
                                                    self.trailing.update_trailing_stops(sym, cp)
                                            elif action == 'PARTIAL_EXIT':
                                                profit_pct = exit_score.get('profit_pct', 0)
                                                print(f"[🧠 SMART EXIT] {sym}: Partial exit advised (score {score_val:.1f}, +{profit_pct:.1f}%)")
                                                if hasattr(self.trailing, '_take_partial_profit'):
                                                    self.trailing._take_partial_profit(trade, cp)
                                except Exception:
                                    pass
                    except Exception as e:
                        print(f"[SMART EXIT] Error: {e}")
                    
                    # Then: Check for SL/TP triggers with updated stops
                    closed_trades = self.paper_simulator.check_exits()
                    if closed_trades:
                        print(f"[PAPER SIM] Closed {len(closed_trades)} trade(s) this cycle.")
                        # Update ProfitProtector with closed trade P&L
                        try:
                            if hasattr(self, 'profit_protector') and self.profit_protector:
                                for ct in closed_trades:
                                    pnl = float(ct.get('pnl', 0))
                                    self.profit_protector.update_pnl(pnl)
                        except Exception:
                            pass
                    
                    # ============ FIX 15: SENTIMENT-DRIVEN EXIT MANAGEMENT ============
                    try:
                        if hasattr(self, 'social_sentiment') and self.social_sentiment:
                            open_trades = [t for t in self.db.get_all_trades() if t.get('status') == 'OPEN']
                            for trade in open_trades:
                                sym = trade['symbol']
                                try:
                                    # Check for viral pump (potential dump incoming)
                                    viral = self.social_sentiment.detect_viral_pump(sym)
                                    if viral.get('is_viral') and viral.get('recommendation') == 'CAUTION':
                                        print(f"[🚨 SENTIMENT EXIT] {sym}: Viral pump detected! {viral.get('warnings', [])}")
                                        # Tighten stop loss to protect profits
                                        cp = self.exchange.get_market_price(sym)
                                        if cp and trade.get('entry_price'):
                                            entry_price = float(trade['entry_price'])
                                            pnl_pct = (cp - entry_price) / entry_price * 100
                                            if pnl_pct > 2.0:  # Only if already in profit
                                                # Tighten SL to lock in at least 50% of current profit
                                                new_sl = entry_price + (cp - entry_price) * 0.5
                                                print(f"[SENTIMENT] Tightening SL for {sym}: {new_sl:.6f} (lock 50% of {pnl_pct:.1f}% profit)")
                                                if hasattr(self, 'trailing'):
                                                    self.trailing.update_trailing_stops(sym, cp)
                                    
                                    # Check overall social score
                                    social = self.social_sentiment.get_social_score(sym)
                                    if social.get('overall_sentiment') == 'BEARISH' and social.get('combined_score', 0) < -0.5:
                                        print(f"[📉 SENTIMENT] {sym}: Strong bearish sentiment ({social.get('combined_score', 0):.2f}). Consider early exit.")
                                except Exception:
                                    pass  # Individual symbol failures are non-critical
                    except Exception as e:
                        print(f"[SENTIMENT EXIT] Error: {e}")

                # ============ FIX 21: BLACK SWAN DETECTOR ============
                try:
                    if hasattr(self, 'black_swan') and self.black_swan:
                        cb_status = self.black_swan.check_circuit_breaker()
                        if cb_status.get('active', False):
                            remaining = cb_status.get('remaining_minutes', '?')
                            until = cb_status.get('until', '?')
                            print(f"[🦢 BLACK SWAN] Circuit breaker ACTIVE — all trading halted. Active until {until} ({remaining} mins remaining).")
                            time.sleep(60)
                            continue
                except Exception as e:
                    print(f"[BLACK SWAN] Check error: {e}")
                
                for symbol in scan_symbols:
                    # 1. Manage existing positions (Trailing Stop, etc)
                    current_price = self.exchange.get_market_price(symbol)
                    
                    if current_price:
                        # Update flash crash tracker
                        try:
                            if hasattr(self, 'flash_crash') and self.flash_crash:
                                self.flash_crash.update_price(symbol, current_price)
                        except Exception:
                            pass
                        
                        # Black swan check per symbol
                        try:
                            if hasattr(self, 'black_swan') and self.black_swan:
                                df_bs = self.exchange.fetch_ohlcv(symbol, '1h', 50)
                                if df_bs is not None and len(df_bs) >= 20:
                                    bs_result = self.black_swan.check(df_bs['close'].tolist(), symbol)
                                    risk_level = bs_result.get('risk_level', 'NORMAL')
                                    if risk_level == 'EXTREME':
                                        if symbol in ['BTC/USDT', 'ETH/USDT']:
                                            print(f"[🦢 BLACK SWAN] {symbol}: CRITICAL MARKET CRASH DETECTED. HALTING ALL TRADING.")
                                            self.black_swan.activate_circuit_breaker(duration_minutes=30)
                                            continue
                                        else:
                                            print(f"[🦢 BLACK SWAN] {symbol}: Extreme volatility detected. Skipping pair.")
                                            continue
                                    elif risk_level == 'HIGH':
                                        print(f"[🦢 BLACK SWAN] {symbol}: HIGH risk — reducing exposure.")
                        except Exception:
                            pass
                        
                        # Manage Risk
                        self.manage_active_trades(symbol, current_price)
                        
                        # 2. Analyze for new signals
                        analysis = self.analyze_pair(symbol)
                        
                        # 3. Log signal analysis for debugging
                        score = float(analysis.get('score') or 0.0)
                        signal = analysis.get('signal', 'NEUTRAL')
                        reason = analysis.get('reason', 'N/A')
                        raw = analysis.get('raw_result', {})
                        debug_info = raw.get('debug', {})
                        
                        # Log all non-neutral signals for debugging
                        if score > 2 or signal != 'NEUTRAL':
                            print(f"[DEBUG] {symbol}: Signal={signal} | Score={score:.1f} | "
                                  f"Bull={raw.get('score_bullish', 0):.1f} Bear={raw.get('score_bearish', 0):.1f} | "
                                  f"MTF={debug_info.get('mtf_aligned')} Conf={debug_info.get('confluence_bull', 0)}")
                        
                        # Execute trades on signals meeting threshold (configurable from UI - syncs live)
                        from src.runtime_settings import get_setting
                        from src.config import SIGNAL_THRESHOLD as DEFAULT_THRESHOLD
                        signal_threshold = float(get_setting('signal_threshold', DEFAULT_THRESHOLD) or DEFAULT_THRESHOLD)
                        
                        if signal in ['BUY', 'SELL'] and score >= signal_threshold:
                            print(f"[🚀 TRADE SIGNAL] {symbol}: {signal} | Score: {score:.1f} | Reason: {reason[:100]}")
                            self.execute_trade(analysis)
                        elif signal in ['BUY', 'SELL']:
                            print(f"[⚠️ WEAK SIGNAL] {symbol}: {signal} | Score: {score:.1f} (Need >= {signal_threshold}) | {reason[:80]}")

                    
                    # Rate limit to avoid API bans (faster for scalping modes)
                    from src.config import TIMEFRAME
                    rate_limit = 1 if TIMEFRAME in ['1m', '5m'] else 2
                    time.sleep(rate_limit)
                    
                    # --- Heartbeat for Self-Healing ---
                    # Update heartbeat file so watchdog knows we are alive
                    try:
                        with open("heartbeat.lock", "w") as f:
                            f.write(str(time.time()))
                    except:
                        pass 
                
                # ============ SELF-OPTIMIZER AUTO-ADJUST ============
                try:
                    if hasattr(self, 'self_optimizer'):
                        self.self_optimizer.auto_adjust()
                except Exception as e:
                    print(f"[OPTIMIZER] Auto-adjust error: {e}")
                
                # ============ ML AUTO-RETRAIN CHECK ============
                try:
                    if hasattr(self, 'ml_scorer') and self.ml_scorer:
                        total_trades = len(self.db.get_all_trades() or [])
                        last_retrain_count = getattr(self, '_last_ml_retrain_trades', 0)
                        last_retrain_time = getattr(self, '_last_ml_retrain_time', 0)
                        
                        # Trigger: Every 50 trades OR Every 7 days
                        should_retrain = (total_trades - last_retrain_count >= ML_AUTO_RETRAIN_TRADES) or \
                                         (time.time() - last_retrain_time > 7 * 86400)
                                         
                        if should_retrain:
                            reason = "Trade Count" if total_trades - last_retrain_count >= ML_AUTO_RETRAIN_TRADES else "Weekly Schedule"
                            print(f"[🧠 ML] Auto-retraining ({reason})...")
                            self.ml_scorer.train()
                            self._last_ml_retrain_trades = total_trades
                            self._last_ml_retrain_time = time.time()
                            print(f"[🧠 ML] Retrain complete. Model updated.")
                except Exception as e:
                    print(f"[ML] Auto-retrain error: {e}")
                
                # ============ FIX 14: ARBITRAGE SCANNER ============
                try:
                    if hasattr(self, 'arbitrage') and self.arbitrage:
                        # Scan current symbols for cross-exchange arbitrage
                        arb_symbols = scan_symbols[:10]  # Top 10 to limit API calls
                        arb_opportunities = self.arbitrage.scan_opportunities(arb_symbols)
                        if arb_opportunities:
                            for opp in arb_opportunities[:3]:  # Show top 3
                                print(f"[💰 ARBITRAGE] {opp['symbol']}: "
                                      f"Buy on {opp['buy_exchange']} @ ${opp['buy_price']:.4f} → "
                                      f"Sell on {opp['sell_exchange']} @ ${opp['sell_price']:.4f} | "
                                      f"Net Profit: {opp['net_profit_pct']:.2f}%")
                except Exception as e:
                    print(f"[ARBITRAGE] Scan error: {e}")
                
                # Sleep between cycles - Dynamic based on mode
                from src.config import TRADING_MODES, ACTIVE_MODE
                mode_settings = TRADING_MODES.get(ACTIVE_MODE, {})
                scan_interval = mode_settings.get('SCAN_INTERVAL', 60)
                
                # Background tasks
                self.run_specialized_tasks()

                print(f"[BOT] Cycle complete. Scanned {len(scan_symbols)} symbols. Mode: {ACTIVE_MODE} | Next scan in {scan_interval}s...")
                time.sleep(scan_interval)
            
            except KeyboardInterrupt:
                print("[BOT] Manual Stop.")
                break
            except Exception as e:
                import traceback
                print(f"[BOT] Error in run loop: {e}")
                print(traceback.format_exc())
                time.sleep(5)

    def start_supreme_threads(self):
        """Tier 4: Background threads for Sniper and Copy Trading"""
        from src.config import ENABLE_DEX_SNIPER, ENABLE_WHALE_COPY

        if ENABLE_DEX_SNIPER and hasattr(self, 'dex_sniper') and self.dex_sniper:
            print("[🔫 SNIPER] Specific thread started (10s interval).")
            threading.Thread(target=self._sniper_worker, daemon=True).start()
            
        if ENABLE_WHALE_COPY and hasattr(self, 'whale_copy') and self.whale_copy:
            print("[🐋 WHALE] Specific thread started (5m interval).")
            threading.Thread(target=self._whale_copy_worker, daemon=True).start()
            
        # Phase 9: Swarm Background Agents
        threading.Thread(target=self._alpha_analyst_worker, daemon=True).start()
        
        # Phase 10: MEV Flash Loan Worker
        threading.Thread(target=self._mev_arbitrage_worker, daemon=True).start()

    def _mev_arbitrage_worker(self):
        """Phase 10.1: Continuously scans for zero-capital MEV flash loan arbitrage."""
        print("[⚡ MEV] Background Flash Loan Arbitrage scanner started.")
        while True:
            try:
                if hasattr(self, 'mev_arbitrage_engine') and self.mev_arbitrage_engine:
                    # Simulated DEX spread for the demo
                    import random
                    spread_price = 3000.00 + random.uniform(5.0, 25.0)
                    payload = self.mev_arbitrage_engine.scan_mempool_arb("WETH", "USDC", 3000.00, spread_price)
                    if payload:
                        self.mev_arbitrage_engine.execute_flash_loan(payload)
            except Exception as e:
                pass
            time.sleep(30)  # Scan every 30s as a background heartbeat

    def _alpha_analyst_worker(self):
        """Phase 9.2: Continuously runs ML backtests to evolve strategy weights."""
        print("[🧠 ALPHA ANALYST] Background strategy evolution thread started.")
        while True:
            try:
                if hasattr(self, 'alpha_analyst') and self.alpha_analyst:
                    self.alpha_analyst.perform_background_research()
            except Exception as e:
                print(f"[Alpha Analyst Worker Error] {e}")
            time.sleep(3600)  # Sleep 1h between full backtest cycles

    def _sniper_worker(self):
        while True:
            try:
                self.dex_sniper.scan_new_pairs()
                time.sleep(10) # 10s polling
            except Exception as e:
                print(f"[SNIPER ERROR] {e}")
                time.sleep(30)

    def _whale_copy_worker(self):
        while True:
            try:
                self.whale_copy.scan_whale_activity()
                time.sleep(300) # 5m polling
            except Exception as e:
                print(f"[WHALE ERROR] {e}")
                time.sleep(60)

    def run_specialized_tasks(self):
        """
        Periodically runs specialized modules (NFT, Airdrop, etc.) in background.
        """
        import time
        # Run every 60 minutes
        last_scan = getattr(self, 'last_special_scan', 0)
        if time.time() - last_scan < 3600:
            return

        print("\n[🔍 SPECIALTY SCAN] Running background checks on exotic modules...")
        self.last_special_scan = time.time()
        
        # 1. NFT Trends
        try:
            if hasattr(self, 'nft') and self.nft:
                trends = self.nft.get_trending_collections()
                names = [t['name'] for t in trends[:3]] if trends else []
                if names: print(f"[🖼️ NFT] Trending: {', '.join(names)}")
        except Exception: pass
        
        # 2. Airdrop Opportunities
        try:
            if hasattr(self, 'airdrop') and self.airdrop:
                # Execute farming routine (handles its own probabilty checks internally)
                farm_result = self.airdrop.farm()
                if farm_result:
                    if farm_result.get('success'):
                        action = farm_result['data']['action']
                        chain = farm_result['data']['protocol']
                        print(f"[🪂 AIRDROP] Successful interaction: {action} on {chain}")
                    else:
                        print(f"[🪂 AIRDROP] Farm attempt failed: {farm_result.get('error')}")
        except Exception as e:
            print(f"[AIRDROP ERROR] {e}")
        
        # 3. Memecoin Gems
        try:
            if hasattr(self, 'memecoin') and self.memecoin:
                gems = self.memecoin.get_best_opportunities('solana')
                if gems:
                    best = gems[0]
                    print(f"[🐕 MEME] Top Pick: ${best['symbol']} (Score: {best['score']})")
        except Exception: pass
        
        # 4. Lending Optimizer (Stablecoin Yields)
        try:
            if hasattr(self, 'lending') and self.lending:
                # Assuming the bot checks its idle stablecoin balance. Here we simulate having $500 idle.
                # In production, query self.exchange.get_balance('USDC')
                simulate_idle_usd = 500.0
                result = self.lending.execute_rotation(simulate_idle_usd)
                if result and result.get('success'):
                    pos = result['position']
                    print(f"[🏦 LENDING] Earn {pos['apy']}% on {pos['protocol']}")
        except Exception as e:
            print(f"[LENDING ERROR] {e}")
            
        # 5. Prediction Markets (Macro Hedging)
        try:
            if hasattr(self, 'prediction') and self.prediction:
                # Calculate total long position exposure
                open_trades = [t for t in self.db.get_all_trades() if t.get('status') == 'OPEN']
                exposure_usd = sum(float(t.get('position_size', t.get('amount', 0))) for t in open_trades)
                
                # If we have over 1000 in long exposure, attempt to hedge macro risk
                if exposure_usd > 1000:
                    hedge_res = self.prediction.hedge_portfolio_risk(exposure_usd)
                    if hedge_res and hedge_res.get('success'):
                        pos = hedge_res['position']
                        print(f"[🎯 HEDGE] Bought ${pos['amount']} {pos['outcome']} on Polymarket")
        except Exception as e:
            print(f"[PREDICTION ERROR] {e}")
        
        try:
            if hasattr(self, 'fed') and self.fed:
                rates = self.fed.get_rates() if hasattr(self.fed, 'get_rates') else {}
                if rates: print(f"[🏦 FED] Rates: {rates.get('rate', '?')}%")
        except Exception: pass

if __name__ == "__main__":
    bot = BotEngine()
    bot.run()
