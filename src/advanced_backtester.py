"""
Advanced Backtesting Framework
Test strategies on historical data before going live.
Features: Walk-Forward Analysis, Monte Carlo Simulation, Regime-Segmented Results.
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from src.exchange_manager import ExchangeManager
from src.strategies.technical_indicators import TechnicalIndicators
from src.strategies.smart_money import SmartMoneyConcepts
from src.strategies.market_regime import MarketRegime
from src.strategies.strategy_engine import StrategyEngine


class AdvancedBacktester:
    """
    Comprehensive backtesting engine with realistic simulation.
    """
    
    def __init__(self, exchange_id: str = 'binance'):
        self.exchange = ExchangeManager(exchange_id)
        self.ti = TechnicalIndicators()
        self.smc = SmartMoneyConcepts()
        self.strategy_engine = StrategyEngine()
        
        # Simulation config
        self.initial_balance = 1000
        self.balance = self.initial_balance
        self.position = None
        self.trades = []
        self.equity_curve = []
        
        # Fee structure
        self.maker_fee = 0.001  # 0.1%
        self.taker_fee = 0.001  # 0.1%
        self.slippage = 0.0005  # 0.05%
    
    # ======================== DATA ========================
    
    def fetch_historical_data(self, symbol: str, timeframe: str = '1h', 
                               days: int = 30) -> pd.DataFrame:
        """
        Fetch historical OHLCV data with pagination for large date ranges.
        Normalizes symbol format (e.g. 'BTCUSDT' -> 'BTC/USDT').
        """
        # Normalize symbol format
        symbol = symbol.strip().upper()
        if '/' not in symbol:
            if 'USDT' in symbol:
                symbol = symbol.replace('USDT', '/USDT')
            elif 'USD' in symbol:
                symbol = symbol.replace('USD', '/USD')
            else:
                # Bare ticker like NKN, PEPE, WIF → append /USDT
                symbol = symbol + '/USDT'
        
        all_data = []
        limit = 1000
        
        candles_per_day = {'1m': 1440, '5m': 288, '15m': 96, '1h': 24, '4h': 6, '1d': 1}
        total_candles = days * candles_per_day.get(timeframe, 24)
        
        since = int((datetime.now() - timedelta(days=days)).timestamp() * 1000)
        
        try:
            # Load markets if not already loaded (required for symbol resolution)
            if not self.exchange.exchange.markets:
                print(f"[BACKTEST] Loading exchange markets...")
                self.exchange.exchange.load_markets()
            
            # Validate symbol exists
            if symbol not in self.exchange.exchange.markets:
                # Try common variations
                alt = symbol.replace('/', '')
                found = False
                for mkt_symbol in self.exchange.exchange.markets:
                    if mkt_symbol.replace('/', '') == alt:
                        symbol = mkt_symbol
                        found = True
                        break
                if not found:
                    print(f"[BACKTEST] Symbol {symbol} not found on exchange. Available similar: {[s for s in list(self.exchange.exchange.markets.keys())[:20]]}")
                    return pd.DataFrame()
            
            fetched = 0
            while fetched < total_candles:
                batch_limit = min(limit, total_candles - fetched)
                ohlcv = self.exchange.exchange.fetch_ohlcv(
                    symbol, timeframe, since=since, limit=batch_limit
                )
                if not ohlcv:
                    break
                all_data.extend(ohlcv)
                fetched += len(ohlcv)
                since = ohlcv[-1][0] + 1  # Next ms after last candle
                if len(ohlcv) < batch_limit:
                    break  # No more data available
            
            if not all_data:
                print(f"[BACKTEST] No data returned for {symbol}. Using mock data for demo.")
                return self._generate_mock_data(days, timeframe)
            
            df = pd.DataFrame(all_data, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            df = df.drop_duplicates(subset='timestamp').sort_values('timestamp').reset_index(drop=True)
            
            print(f"[BACKTEST] Fetched {len(df)} candles for {symbol}")
            return df
            
        except Exception as e:
            print(f"[BACKTEST] Error fetching data for {symbol}: {e}. Using mock data.")
            return self._generate_mock_data(days, timeframe)
            
    def _generate_mock_data(self, days: int, timeframe: str) -> pd.DataFrame:
        """Generate synthetic candlestick data for UI testing when offline."""
        candles_per_day = {'1m': 1440, '5m': 288, '15m': 96, '1h': 24, '4h': 6, '1d': 1}
        num_candles = days * candles_per_day.get(timeframe, 24)
        
        now = datetime.now()
        freq = {'1m': '1min', '5m': '5min', '15m': '15min', '1h': '1H', '4h': '4H', '1d': '1D'}.get(timeframe, '1H')
        
        # Create timestamps extending backward from now
        timestamps = [now - timedelta(minutes=(i * int(timeframe[:-1]) if timeframe.endswith('m') else i * int(timeframe[:-1]) * 60)) for i in range(num_candles)]
        timestamps.reverse()
        
        data = []
        current_price = 50000.0 if 'BTC' in str(timeframe) else 100.0  # arbitrary start
        
        for ts in timestamps:
            # Random walk
            volatility = current_price * 0.005
            change = np.random.normal(0, volatility)
            
            close = current_price + change
            high = max(current_price, close) + abs(np.random.normal(0, volatility/2))
            low = min(current_price, close) - abs(np.random.normal(0, volatility/2))
            
            data.append({
                'timestamp': ts,
                'open': current_price,
                'high': high,
                'low': low,
                'close': close,
                'volume': np.random.uniform(10, 1000)
            })
            current_price = close
            
        return pd.DataFrame(data)
    
    def add_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add all technical indicators to DataFrame."""
        df = self.ti.add_all_indicators(df)
        df = self.smc.analyze(df)
        return df
    
    # ======================== SIGNALS ========================
    
    def generate_signals(self, df: pd.DataFrame, threshold: float = 3.0,
                         strategy_name: str = 'core') -> pd.DataFrame:
        """
        Generate trading signals using core StrategyEngine, built-in variants, or custom strategies.
        """
        signals = []
        scores = []
        reasons = []
        
        BUILTIN_STRATEGIES = {'core', 'smc_only', 'technical_only', 'momentum', 'mean_reversion', 'scalper'}
        
        # Load custom strategy if not a built-in
        custom_strategy = None
        if strategy_name not in BUILTIN_STRATEGIES:
            custom_strategy = self._load_custom_strategy(strategy_name)
        
        # Simulate Higher Timeframe Trend (4h)
        df_4h = df.resample('4h', on='timestamp').agg({
            'open': 'first', 'high': 'max', 'low': 'min', 'close': 'last', 'volume': 'sum'
        }).dropna()
        
        df_4h['EMA_20'] = df_4h['close'].ewm(span=20).mean()
        df_4h['EMA_50'] = df_4h['close'].ewm(span=50).mean()
        
        print(f" [Backtest] Simulating signals with strategy: {strategy_name}...")
        
        for i in range(len(df)):
            if i < 50:
                signals.append('NEUTRAL')
                scores.append(0)
                reasons.append("Initializing")
                continue
            
            row = df.iloc[[i]].copy()
            
            if custom_strategy:
                # ── Custom strategy from user_strategies/ ──
                try:
                    result = custom_strategy.evaluate(row)
                    signals.append(result.get('signal', 'NEUTRAL'))
                    scores.append(result.get('score', 0))
                    reasons.append(result.get('reason', 'Custom'))
                except Exception:
                    signals.append('NEUTRAL')
                    scores.append(0)
                    reasons.append('Error')
            
            elif strategy_name == 'core':
                # ── Full Core Strategy Engine (all 60+ modules) ──
                ema_20 = row['EMA_20'].iloc[0] if 'EMA_20' in row.columns else 0
                ema_50 = row['EMA_50'].iloc[0] if 'EMA_50' in row.columns else 0
                trend_bullish = ema_20 > ema_50
                trend_bearish = ema_20 < ema_50
                
                result = self.strategy_engine.evaluate(
                    row, trend_bullish_4h=trend_bullish, trend_bearish_4h=trend_bearish,
                    sentiment_score=0, sweep_buy=False, sweep_sell=False
                )
                signal_val = result['signal']
                signals.append(signal_val)
                if signal_val == 'BUY':
                    scores.append(result.get('score_bullish', 0))
                elif signal_val == 'SELL':
                    scores.append(result.get('score_bearish', 0))
                else:
                    scores.append(0)
                reasons.append(result['reason'])
            
            else:
                # ── Built-in strategy variants ──
                signal_val, score_val, reason_val = self._evaluate_builtin_variant(
                    strategy_name, df, i, row
                )
                signals.append(signal_val)
                scores.append(score_val)
                reasons.append(reason_val)
        
        df = df.copy()
        df['signal'] = signals
        df['score'] = scores
        df['reason'] = reasons
        
        return df

    def _evaluate_builtin_variant(self, strategy_name, df, i, row):
        """Evaluate built-in strategy variants using indicator subsets."""
        close = row['close'].iloc[0]
        
        # Get common indicators
        rsi = row['RSI'].iloc[0] if 'RSI' in row.columns else 50
        macd = row['MACD'].iloc[0] if 'MACD' in row.columns else 0
        macd_sig = row['MACD_Signal'].iloc[0] if 'MACD_Signal' in row.columns else 0
        bb_upper = row['BB_Upper'].iloc[0] if 'BB_Upper' in row.columns else close * 1.02
        bb_lower = row['BB_Lower'].iloc[0] if 'BB_Lower' in row.columns else close * 0.98
        ema_9 = row['EMA_9'].iloc[0] if 'EMA_9' in row.columns else close
        ema_20 = row['EMA_20'].iloc[0] if 'EMA_20' in row.columns else close
        ema_50 = row['EMA_50'].iloc[0] if 'EMA_50' in row.columns else close
        vol = row['volume'].iloc[0] if 'volume' in row.columns else 0
        
        # Average volume (last 20 bars)
        avg_vol = df['volume'].iloc[max(0,i-20):i].mean() if i > 20 else vol
        vol_ratio = vol / avg_vol if avg_vol > 0 else 1.0
        
        # ── SMC ONLY ──
        if strategy_name == 'smc_only':
            score = 0
            reason_parts = []
            
            # Order Block: significant reversal candle
            if i >= 3:
                prev3 = df.iloc[i-3:i]
                bearish_run = all(prev3['close'].iloc[j] < prev3['open'].iloc[j] for j in range(min(3, len(prev3))))
                bullish_reversal = close > row['open'].iloc[0] and (close - row['open'].iloc[0]) > (row['high'].iloc[0] - row['low'].iloc[0]) * 0.6
                if bearish_run and bullish_reversal:
                    score += 4
                    reason_parts.append('Bullish OB')
                
                bullish_run = all(prev3['close'].iloc[j] > prev3['open'].iloc[j] for j in range(min(3, len(prev3))))
                bearish_reversal = close < row['open'].iloc[0] and (row['open'].iloc[0] - close) > (row['high'].iloc[0] - row['low'].iloc[0]) * 0.6
                if bullish_run and bearish_reversal:
                    score -= 4
                    reason_parts.append('Bearish OB')
            
            # Fair Value Gap
            if i >= 2:
                candle_0 = df.iloc[i]
                candle_2 = df.iloc[i-2]
                if candle_0['low'] > candle_2['high']:
                    score -= 2
                    reason_parts.append('Bearish FVG')
                if candle_0['high'] < candle_2['low']:
                    score += 2
                    reason_parts.append('Bullish FVG')
            
            # Break of Structure
            if i >= 10:
                recent_high = df['high'].iloc[i-10:i].max()
                recent_low = df['low'].iloc[i-10:i].min()
                if close > recent_high:
                    score += 3
                    reason_parts.append('BOS Bullish')
                elif close < recent_low:
                    score -= 3
                    reason_parts.append('BOS Bearish')
            
            if score >= 4:
                return 'BUY', score, 'SMC: ' + ', '.join(reason_parts)
            elif score <= -4:
                return 'SELL', abs(score), 'SMC: ' + ', '.join(reason_parts)
            return 'NEUTRAL', 0, 'SMC: No setup'
        
        # ── TECHNICAL ONLY ──
        elif strategy_name == 'technical_only':
            score = 0
            reason_parts = []
            
            if rsi < 30:
                score += 2; reason_parts.append(f'RSI oversold ({rsi:.0f})')
            elif rsi > 70:
                score -= 2; reason_parts.append(f'RSI overbought ({rsi:.0f})')
            
            if macd > macd_sig and macd > 0:
                score += 2; reason_parts.append('MACD bullish')
            elif macd < macd_sig and macd < 0:
                score -= 2; reason_parts.append('MACD bearish')
            
            if close < bb_lower:
                score += 2; reason_parts.append('Below BB Lower')
            elif close > bb_upper:
                score -= 2; reason_parts.append('Above BB Upper')
            
            if ema_20 > ema_50:
                score += 1; reason_parts.append('EMA bullish trend')
            elif ema_20 < ema_50:
                score -= 1; reason_parts.append('EMA bearish trend')
            
            if score >= 3:
                return 'BUY', score, 'TA: ' + ', '.join(reason_parts)
            elif score <= -3:
                return 'SELL', abs(score), 'TA: ' + ', '.join(reason_parts)
            return 'NEUTRAL', 0, 'TA: No confirmation'

        # ── MOMENTUM ──
        elif strategy_name == 'momentum':
            score = 0
            reason_parts = []
            
            # RSI momentum zone (not oversold, trending up)
            if 40 < rsi < 70 and ema_9 > ema_20:
                score += 2; reason_parts.append('RSI momentum zone')
            elif 30 < rsi < 60 and ema_9 < ema_20:
                score -= 2; reason_parts.append('RSI bearish momentum')
            
            # MACD crossing
            if macd > macd_sig:
                score += 2; reason_parts.append('MACD cross up')
            elif macd < macd_sig:
                score -= 2; reason_parts.append('MACD cross down')
            
            # Volume breakout
            if vol_ratio > 1.5:
                if close > ema_20:
                    score += 2; reason_parts.append(f'Vol breakout up ({vol_ratio:.1f}x)')
                else:
                    score -= 2; reason_parts.append(f'Vol breakout down ({vol_ratio:.1f}x)')
            
            if score >= 4:
                return 'BUY', score, 'MOM: ' + ', '.join(reason_parts)
            elif score <= -4:
                return 'SELL', abs(score), 'MOM: ' + ', '.join(reason_parts)
            return 'NEUTRAL', 0, 'MOM: No setup'
        
        # ── MEAN REVERSION ──
        elif strategy_name == 'mean_reversion':
            score = 0
            reason_parts = []
            
            # Bollinger Band bounce
            bb_width = (bb_upper - bb_lower) / close if close > 0 else 0
            if close <= bb_lower and rsi < 35:
                score += 4; reason_parts.append('BB lower bounce + RSI oversold')
            elif close >= bb_upper and rsi > 65:
                score -= 4; reason_parts.append('BB upper rejection + RSI overbought')
            elif close < bb_lower * 1.005:
                score += 2; reason_parts.append('Near BB lower')
            elif close > bb_upper * 0.995:
                score -= 2; reason_parts.append('Near BB upper')
            
            # RSI extreme + mean reversion
            if rsi < 25:
                score += 3; reason_parts.append(f'RSI extreme oversold ({rsi:.0f})')
            elif rsi > 75:
                score -= 3; reason_parts.append(f'RSI extreme overbought ({rsi:.0f})')
            
            # Distance from 20 EMA (reversion target)
            dist_pct = (close - ema_20) / ema_20 * 100 if ema_20 > 0 else 0
            if dist_pct < -2:
                score += 2; reason_parts.append(f'Far below EMA20 ({dist_pct:.1f}%)')
            elif dist_pct > 2:
                score -= 2; reason_parts.append(f'Far above EMA20 ({dist_pct:.1f}%)')
            
            if score >= 4:
                return 'BUY', score, 'MR: ' + ', '.join(reason_parts)
            elif score <= -4:
                return 'SELL', abs(score), 'MR: ' + ', '.join(reason_parts)
            return 'NEUTRAL', 0, 'MR: No setup'
        
        # ── SCALPER ──
        elif strategy_name == 'scalper':
            score = 0
            reason_parts = []
            
            # EMA 9/20 cross
            if ema_9 > ema_20 and i > 1:
                prev_ema9 = df['EMA_9'].iloc[i-1] if 'EMA_9' in df.columns else ema_9
                prev_ema20 = df['EMA_20'].iloc[i-1] if 'EMA_20' in df.columns else ema_20
                if prev_ema9 <= prev_ema20:
                    score += 4; reason_parts.append('EMA 9/20 golden cross')
                else:
                    score += 1; reason_parts.append('EMA bullish')
            elif ema_9 < ema_20 and i > 1:
                prev_ema9 = df['EMA_9'].iloc[i-1] if 'EMA_9' in df.columns else ema_9
                prev_ema20 = df['EMA_20'].iloc[i-1] if 'EMA_20' in df.columns else ema_20
                if prev_ema9 >= prev_ema20:
                    score -= 4; reason_parts.append('EMA 9/20 death cross')
                else:
                    score -= 1; reason_parts.append('EMA bearish')
            
            # Quick RSI
            if rsi < 35:
                score += 2; reason_parts.append('RSI quick oversold')
            elif rsi > 65:
                score -= 2; reason_parts.append('RSI quick overbought')
            
            # Volume confirmation
            if vol_ratio > 1.3:
                reason_parts.append(f'Vol confirm ({vol_ratio:.1f}x)')
                score += 1 if score > 0 else -1
            
            if score >= 3:
                return 'BUY', score, 'SCALP: ' + ', '.join(reason_parts)
            elif score <= -3:
                return 'SELL', abs(score), 'SCALP: ' + ', '.join(reason_parts)
            return 'NEUTRAL', 0, 'SCALP: No setup'
        
        return 'NEUTRAL', 0, 'Unknown strategy'
    
    def _load_custom_strategy(self, name: str):
        """Dynamically load a custom strategy from user_strategies/."""
        import importlib
        try:
            mod = importlib.import_module(f'user_strategies.{name}')
            # Convention: strategy class is named same as file in PascalCase
            class_name = ''.join(w.capitalize() for w in name.split('_'))
            cls = getattr(mod, class_name, None)
            if cls:
                return cls()
        except Exception as e:
            print(f"[BACKTEST] Could not load strategy '{name}': {e}")
        return None
    
    # ======================== SIMULATION ========================
    
    def simulate(self, df: pd.DataFrame, stop_loss_pct: float = 0.015, 
                 take_profit_pct: float = 0.05, risk_per_trade: float = 0.02) -> dict:
        """
        Run backtest simulation.
        """
        self.balance = self.initial_balance
        self.position = None
        self.trades = []
        self.equity_curve = [self.initial_balance]
        self._equity_timestamps = []
        
        for i in range(len(df)):
            row = df.iloc[i]
            signal = row.get('signal', 'NEUTRAL')
            ts = row.get('timestamp', datetime.now())
            
            # Check exits first if in position
            if self.position:
                if row['low'] <= self.position['stop_loss']:
                    self._close_position(row, self.position['stop_loss'], 'STOP_LOSS')
                elif row['high'] >= self.position['take_profit']:
                    self._close_position(row, self.position['take_profit'], 'TAKE_PROFIT')
                elif signal == 'SELL':
                    self._close_position(row, row['close'], 'SIGNAL')
            
            # Check entries
            if not self.position and signal == 'BUY':
                # Position sizing: risk-based Kelly sizing
                # risk_per_trade% of balance is the max LOSS on a stop-loss hit
                # So: position_size * stop_loss% = balance * risk%
                # => position_size = (balance * risk%) / stop_loss%
                max_alloc = self.balance * 0.95  # Keep 5% reserve
                risk_based = (self.balance * risk_per_trade) / stop_loss_pct if stop_loss_pct > 0 else max_alloc
                position_size = min(risk_based, max_alloc)
                
                if position_size < 10:  # Min $10 trade
                    self.equity_curve.append(self.balance)
                    self._equity_timestamps.append(str(ts))
                    continue
                
                entry_price = row['close'] * (1 + self.slippage)
                entry_fee = position_size * self.taker_fee
                amount = (position_size - entry_fee) / entry_price
                
                self.position = {
                    'entry_price': entry_price,
                    'entry_time': ts,
                    'size_usd': position_size,
                    'amount': amount,
                    'stop_loss': entry_price * (1 - stop_loss_pct),
                    'take_profit': entry_price * (1 + take_profit_pct)
                }
                self.balance -= position_size
            
            # Track equity
            current_equity = self.balance
            if self.position:
                current_equity += self.position['amount'] * row['close']
            self.equity_curve.append(current_equity)
            self._equity_timestamps.append(str(ts))
        
        # Close any remaining position at end
        if self.position:
            self._close_position(df.iloc[-1], df.iloc[-1]['close'], 'END_OF_DATA')
        
        # Save dataframe for _calculate_results to extract raw candles
        self._last_df = df
        
        return self._calculate_results()
    
    def _close_position(self, row, exit_price: float, reason: str):
        """Close current position. Fees deducted exactly once per side."""
        exit_price_adj = exit_price * (1 - self.slippage)
        
        # Gross proceeds from selling the asset
        gross_proceeds = self.position['amount'] * exit_price_adj
        exit_fee = gross_proceeds * self.taker_fee
        net_proceeds = gross_proceeds - exit_fee
        
        # PnL = what we got back - what we originally spent
        pnl = net_proceeds - self.position['size_usd']
        
        # Determine regime at trade time
        regime = 'SIDEWAYS'
        ema20 = row.get('EMA_20', 0)
        ema50 = row.get('EMA_50', 0)
        if ema20 and ema50:
            diff_pct = (ema20 - ema50) / ema50 * 100 if ema50 else 0
            if diff_pct > 0.5:
                regime = 'BULL'
            elif diff_pct < -0.5:
                regime = 'BEAR'
        
        self.trades.append({
            'entry_time': str(self.position['entry_time']),
            'exit_time': str(row.get('timestamp', '')),
            'entry_price': round(self.position['entry_price'], 6),
            'exit_price': round(exit_price_adj, 6),
            'amount': self.position['amount'],
            'pnl': round(pnl, 4),
            'pnl_pct': round((pnl / self.position['size_usd']) * 100, 2),
            'reason': reason,
            'regime': regime
        })
        
        # Add net proceeds back to balance (fee already deducted)
        self.balance += net_proceeds
        self.position = None
    
    # ======================== METRICS ========================
    
    def _calculate_results(self) -> dict:
        """Calculate comprehensive backtest performance metrics."""
        if not self.trades:
            return {'error': 'No trades executed', 'total_trades': 0}
        
        wins = [t for t in self.trades if t['pnl'] > 0]
        losses = [t for t in self.trades if t['pnl'] <= 0]
        
        total_pnl = sum(t['pnl'] for t in self.trades)
        
        # Equity & drawdown
        equity = np.array(self.equity_curve)
        peak = np.maximum.accumulate(equity)
        drawdown = (peak - equity) / peak * 100
        max_drawdown = float(drawdown.max())
        
        # Max drawdown duration (in candles)
        dd_duration = 0
        max_dd_duration = 0
        for i in range(1, len(equity)):
            if equity[i] < peak[i]:
                dd_duration += 1
                max_dd_duration = max(max_dd_duration, dd_duration)
            else:
                dd_duration = 0
        
        # Returns series
        returns = np.diff(equity) / equity[:-1]
        returns = returns[np.isfinite(returns)]
        
        # Sharpe Ratio
        sharpe = 0.0
        if len(returns) > 1 and np.std(returns) > 0:
            sharpe = float((np.mean(returns) / np.std(returns)) * np.sqrt(252))
        
        # Sortino Ratio (downside deviation only)
        sortino = 0.0
        downside = returns[returns < 0]
        if len(downside) > 1 and np.std(downside) > 0:
            sortino = float((np.mean(returns) / np.std(downside)) * np.sqrt(252))
        
        # Calmar Ratio (return / max drawdown)
        total_return_pct = (self.balance / self.initial_balance - 1) * 100
        calmar = float(total_return_pct / max_drawdown) if max_drawdown > 0 else 0.0
        
        # Value at Risk (95%)
        var_95 = float(np.percentile(returns, 5) * 100) if len(returns) > 10 else 0.0
        
        # Profit factor
        gross_profit = sum(t['pnl'] for t in wins) if wins else 0
        gross_loss = abs(sum(t['pnl'] for t in losses)) if losses else 1
        profit_factor = gross_profit / gross_loss if gross_loss > 0 else float('inf')
        
        # Average trade duration
        avg_duration = 'N/A'
        try:
            durations = []
            for t in self.trades:
                entry = pd.to_datetime(t['entry_time'])
                exit_ = pd.to_datetime(t['exit_time'])
                durations.append((exit_ - entry).total_seconds() / 3600)
            if durations:
                avg_h = np.mean(durations)
                avg_duration = f"{avg_h:.1f}h"
        except Exception:
            pass
        
        # Monthly returns
        monthly_returns = self._calculate_monthly_returns()
        
        # Regime breakdown
        regime_stats = self._calculate_regime_stats()
        
        # Downsample equity curve for chart (max 500 points)
        ec_len = len(self.equity_curve)
        step = max(1, ec_len // 500)
        sampled_equity = [round(self.equity_curve[i], 2) for i in range(0, ec_len, step)]
        sampled_drawdown = [round(float(drawdown[i]), 2) for i in range(0, min(len(drawdown), ec_len), step)]
        sampled_timestamps = [self._equity_timestamps[i] if i < len(self._equity_timestamps) else '' for i in range(0, ec_len, step)]
        
        return {
            'total_trades': len(self.trades),
            'wins': len(wins),
            'losses': len(losses),
            'win_rate': round((len(wins) / len(self.trades)) * 100, 1),
            'total_pnl': round(total_pnl, 2),
            'total_return_pct': round(total_return_pct, 2),
            'final_balance': round(self.balance, 2),
            'initial_balance': self.initial_balance,
            'max_drawdown_pct': round(max_drawdown, 2),
            'max_dd_duration': max_dd_duration,
            'sharpe_ratio': round(sharpe, 2),
            'sortino_ratio': round(sortino, 2),
            'calmar_ratio': round(calmar, 2),
            'var_95': round(var_95, 2),
            'profit_factor': round(min(profit_factor, 999), 2),
            'avg_win': round(sum(t['pnl'] for t in wins) / len(wins), 2) if wins else 0,
            'avg_loss': round(sum(t['pnl'] for t in losses) / len(losses), 2) if losses else 0,
            'avg_duration': avg_duration,
            'trades': self.trades[:200],  # Cap for API response size
            'equity_curve': sampled_equity,
            'drawdown_curve': sampled_drawdown,
            'equity_timestamps': sampled_timestamps,
            'monthly_returns': monthly_returns,
            'regime_stats': regime_stats,
            'market_data': self._extract_market_data()
        }
    
    def _extract_market_data(self) -> list:
        """Extracts OCHL data for frontend charting (max 1500 candles)."""
        if not hasattr(self, '_last_df') or self._last_df is None or self._last_df.empty:
            return []
        
        try:
            # Drop NaN to avoid JSON serialization errors
            df_safe = self._last_df.dropna(subset=['close'])
            
            # Limit to last 1500 candles to prevent huge API payloads
            if len(df_safe) > 1500:
                df_safe = df_safe.iloc[-1500:]
                
            market_data = []
            for _, row in df_safe.iterrows():
                market_data.append({
                    'timestamp': str(row.get('timestamp', '')),
                    'open': float(row.get('open', 0)),
                    'high': float(row.get('high', 0)),
                    'low': float(row.get('low', 0)),
                    'close': float(row.get('close', 0)),
                    'volume': float(row.get('volume', 0))
                })
            return market_data
        except Exception as e:
            print(f"[BACKTEST] Error extracting market data: {e}")
            return []
    
    def _calculate_monthly_returns(self) -> list:
        """Calculate monthly return breakdown."""
        try:
            monthly = {}
            for t in self.trades:
                month = t['exit_time'][:7]  # YYYY-MM
                if month not in monthly:
                    monthly[month] = {'pnl': 0, 'trades': 0, 'wins': 0}
                monthly[month]['pnl'] += t['pnl']
                monthly[month]['trades'] += 1
                if t['pnl'] > 0:
                    monthly[month]['wins'] += 1
            
            return [
                {
                    'month': k,
                    'pnl': round(v['pnl'], 2),
                    'trades': v['trades'],
                    'win_rate': round(v['wins'] / v['trades'] * 100, 1) if v['trades'] > 0 else 0
                }
                for k, v in sorted(monthly.items())
            ]
        except Exception:
            return []
    
    def _calculate_regime_stats(self) -> dict:
        """Per-regime performance breakdown."""
        regimes = {'BULL': [], 'BEAR': [], 'SIDEWAYS': []}
        for t in self.trades:
            r = t.get('regime', 'SIDEWAYS')
            if r in regimes:
                regimes[r].append(t)
        
        stats = {}
        for regime, trades in regimes.items():
            if not trades:
                stats[regime] = {'trades': 0, 'win_rate': 0, 'avg_pnl': 0, 'total_pnl': 0}
                continue
            wins = [t for t in trades if t['pnl'] > 0]
            total = sum(t['pnl'] for t in trades)
            stats[regime] = {
                'trades': len(trades),
                'win_rate': round(len(wins) / len(trades) * 100, 1),
                'avg_pnl': round(total / len(trades), 2),
                'total_pnl': round(total, 2)
            }
        return stats
    
    # ======================== WALK-FORWARD ========================
    
    def walk_forward(self, df: pd.DataFrame, n_windows: int = 5,
                     is_ratio: float = 0.7, strategy_name: str = 'core') -> dict:
        """
        Walk-Forward Analysis.
        Splits data into n_windows. For each window:
          - In-sample (is_ratio): optimize SL/TP
          - Out-of-sample: test with best params
        Returns per-window and cumulative OOS results.
        """
        total_len = len(df)
        window_size = total_len // n_windows
        if window_size < 100:
            return {'error': 'Not enough data for walk-forward', 'windows': []}
        
        windows = []
        cumulative_oos_equity = [self.initial_balance]
        running_balance = self.initial_balance
        
        for w in range(n_windows):
            start = w * window_size
            end = min(start + window_size, total_len)
            window_df = df.iloc[start:end].copy()
            
            is_end = int(len(window_df) * is_ratio)
            is_df = window_df.iloc[:is_end].copy()
            oos_df = window_df.iloc[is_end:].copy()
            
            if len(is_df) < 50 or len(oos_df) < 10:
                continue
            
            # Optimize on in-sample
            best_sl, best_tp, best_sharpe = 0.015, 0.05, -999
            for sl in [0.01, 0.015, 0.02, 0.025]:
                for tp in [0.03, 0.04, 0.05, 0.06, 0.08]:
                    try:
                        is_signals = self.generate_signals(is_df.copy(), strategy_name=strategy_name)
                        result = self.simulate(is_signals, sl, tp)
                        if result.get('sharpe_ratio', -999) > best_sharpe:
                            best_sharpe = result['sharpe_ratio']
                            best_sl = sl
                            best_tp = tp
                    except Exception:
                        pass
            
            # Test on out-of-sample with best params
            try:
                oos_signals = self.generate_signals(oos_df.copy(), strategy_name=strategy_name)
                self.initial_balance = running_balance
                oos_result = self.simulate(oos_signals, best_sl, best_tp)
                running_balance = oos_result.get('final_balance', running_balance)
                cumulative_oos_equity.append(round(running_balance, 2))
                
                windows.append({
                    'window': w + 1,
                    'is_candles': len(is_df),
                    'oos_candles': len(oos_df),
                    'best_sl': best_sl,
                    'best_tp': best_tp,
                    'is_sharpe': round(best_sharpe, 2),
                    'oos_return': oos_result.get('total_return_pct', 0),
                    'oos_win_rate': oos_result.get('win_rate', 0),
                    'oos_trades': oos_result.get('total_trades', 0),
                    'oos_sharpe': oos_result.get('sharpe_ratio', 0)
                })
            except Exception:
                pass
        
        # Reset initial balance
        self.initial_balance = 1000
        
        total_oos_return = round((running_balance / 1000 - 1) * 100, 2)
        
        return {
            'windows': windows,
            'cumulative_oos_equity': cumulative_oos_equity,
            'total_oos_return': total_oos_return,
            'n_windows': len(windows)
        }
    
    # ======================== MONTE CARLO ========================
    
    def monte_carlo(self, n_simulations: int = 1000) -> dict:
        """
        Monte Carlo simulation.
        Shuffles trade PnL order n_simulations times to estimate:
        - Max drawdown distribution
        - Ruin probability
        - Confidence intervals
        """
        if not self.trades or len(self.trades) < 5:
            return {'error': 'Need at least 5 trades for Monte Carlo'}
        
        pnls = [t['pnl'] for t in self.trades]
        initial = self.initial_balance
        
        max_drawdowns = []
        final_balances = []
        ruin_count = 0
        ruin_threshold = initial * 0.5  # 50% loss = ruin
        
        for _ in range(n_simulations):
            shuffled = np.random.permutation(pnls)
            equity = [initial]
            for pnl in shuffled:
                equity.append(equity[-1] + pnl)
            
            eq = np.array(equity)
            peak = np.maximum.accumulate(eq)
            dd = (peak - eq) / peak * 100
            max_drawdowns.append(float(dd.max()))
            final_balances.append(float(eq[-1]))
            
            if eq.min() <= ruin_threshold:
                ruin_count += 1
        
        max_drawdowns = np.array(max_drawdowns)
        final_balances = np.array(final_balances)
        
        # Histogram bins for drawdown distribution
        hist_counts, hist_edges = np.histogram(max_drawdowns, bins=30)
        histogram = [
            {'bin': round(float(hist_edges[i]), 1), 'count': int(hist_counts[i])}
            for i in range(len(hist_counts))
        ]
        
        return {
            'simulations': n_simulations,
            'original_trades': len(self.trades),
            'median_max_dd': round(float(np.median(max_drawdowns)), 2),
            'p95_max_dd': round(float(np.percentile(max_drawdowns, 95)), 2),
            'p99_max_dd': round(float(np.percentile(max_drawdowns, 99)), 2),
            'worst_max_dd': round(float(max_drawdowns.max()), 2),
            'ruin_probability': round(ruin_count / n_simulations * 100, 2),
            'median_final_balance': round(float(np.median(final_balances)), 2),
            'p5_final_balance': round(float(np.percentile(final_balances, 5)), 2),
            'p95_final_balance': round(float(np.percentile(final_balances, 95)), 2),
            'histogram': histogram
        }
    
    # ======================== FULL RUN ========================
    
    def run_full_backtest(self, symbol: str, timeframe: str = '1h', days: int = 30,
                           threshold: float = 3.0, stop_loss: float = 0.015,
                           take_profit: float = 0.05, strategy_name: str = 'core') -> dict:
        """Run complete backtest with all steps."""
        print(f"[BACKTEST] Running {days} day backtest for {symbol} on {timeframe}...")
        
        df = self.fetch_historical_data(symbol, timeframe, days)
        if df.empty:
            return {'error': f'Could not fetch data for {symbol}. Ensure it exists on the exchange (e.g. PEPE/USDT).'}
        
        print(f"[BACKTEST] Fetched {len(df)} candles")
        
        df = self.add_indicators(df)
        print(f"[BACKTEST] Added indicators")
        
        df = self.generate_signals(df, threshold, strategy_name)
        signal_counts = df['signal'].value_counts()
        print(f"[BACKTEST] Generated signals: {signal_counts.to_dict()}")
        
        results = self.simulate(df, stop_loss, take_profit)
        print(f"[BACKTEST] Completed: {results.get('total_trades', 0)} trades, {results.get('total_return_pct', 0)}% return")
        
        return results
    
    def optimize_parameters(self, symbol: str, timeframe: str = '1h', days: int = 30) -> dict:
        """Grid search for optimal parameters."""
        results = []
        
        thresholds = [2.0, 2.5, 3.0, 3.5, 4.0]
        stop_losses = [0.01, 0.015, 0.02]
        take_profits = [0.03, 0.04, 0.05, 0.06]
        
        df = self.fetch_historical_data(symbol, timeframe, days)
        if df.empty:
            return {'error': 'Could not fetch data'}
        
        df = self.add_indicators(df)
        
        for threshold in thresholds:
            df_signals = self.generate_signals(df.copy(), threshold)
            
            for sl in stop_losses:
                for tp in take_profits:
                    try:
                        result = self.simulate(df_signals.copy(), sl, tp)
                        results.append({
                            'threshold': threshold,
                            'stop_loss': sl,
                            'take_profit': tp,
                            'win_rate': result['win_rate'],
                            'total_return': result['total_return_pct'],
                            'max_drawdown': result['max_drawdown_pct'],
                            'sharpe': result['sharpe_ratio']
                        })
                    except:
                        pass
        
        results.sort(key=lambda x: x.get('sharpe', 0), reverse=True)
        
        return {
            'best': results[0] if results else None,
            'all_results': results[:10]
        }
    
    @staticmethod
    def list_strategies() -> list:
        """List available strategies (built-in + user custom)."""
        import os
        strategies = [
            {'id': 'core', 'name': 'Core Strategy Engine (Full 60+ Modules)',
             'type': 'built-in',
             'description': 'Full strategy with SMC, ML, Regime, Sentiment, and all 60+ modules'},
            {'id': 'smc_only', 'name': 'Smart Money Concepts (SMC Only)',
             'type': 'built-in',
             'description': 'Order blocks, fair value gaps, liquidity sweeps, break of structure'},
            {'id': 'technical_only', 'name': 'Technical Analysis Only',
             'type': 'built-in',
             'description': 'RSI, MACD, Bollinger, EMA crossovers, volume analysis'},
            {'id': 'momentum', 'name': 'Momentum Strategy',
             'type': 'built-in',
             'description': 'RSI + MACD + Volume breakout momentum plays'},
            {'id': 'mean_reversion', 'name': 'Mean Reversion Strategy',
             'type': 'built-in',
             'description': 'Bollinger Band bounces + RSI oversold/overbought reversals'},
            {'id': 'scalper', 'name': 'Scalper (High Frequency)',
             'type': 'built-in',
             'description': 'Tight SL/TP, EMA crossovers on low timeframes, fast entries'},
        ]
        
        user_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'user_strategies')
        if os.path.exists(user_dir):
            for f in os.listdir(user_dir):
                if f.endswith('.py') and not f.startswith('_'):
                    name = f[:-3]
                    strategies.append({
                        'id': name,
                        'name': name.replace('_', ' ').title(),
                        'type': 'custom',
                        'description': f'User strategy: {name}'
                    })
        
        return strategies
