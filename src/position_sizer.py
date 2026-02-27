"""
Dynamic Position Sizing - ULTIMATE EDITION
Kelly Criterion + Win Streak Scaling + Volatility Adjustment + Drawdown Protection
"""
import numpy as np
from datetime import datetime, timedelta
from src.database_manager import DatabaseManager


class PositionSizer:
    """
    Calculates optimal position size using advanced risk management.
    
    Features:
    - Kelly Criterion based on win rate
    - Win streak scaling (hot hand effect)
    - Volatility adjustment (reduce size in high ATR)
    - Drawdown protection (pause at risk limits)
    - Signal quality multiplier
    """
    
    def __init__(self, db: DatabaseManager = None):
        self.db = db or DatabaseManager()
        
        # ============ SCALING CONFIG ============
        self.base_risk_pct = 0.02           # 2% base per trade
        self.max_position_pct = 0.15        # Max 15% of portfolio in one trade
        self.min_position_usd = 10.0        # Minimum $10 per trade
        
        # Win Streak Scaling
        self.win_streak_boost = 0.20        # +20% per consecutive win
        self.max_streak_boost = 0.50        # Cap at +50% total
        self.loss_reset = True              # Reset to base on loss
        
        # Volatility Adjustment
        self.high_vol_threshold = 0.03      # >3% daily vol = high
        self.high_vol_reduction = 0.50      # Reduce to 50% in high vol
        
        # Drawdown Protection
        self.daily_dd_warning = 0.03        # 3% daily DD = warning
        self.daily_dd_reduce = 0.05         # 5% daily DD = reduce size
        self.daily_dd_pause = 0.10          # 10% daily DD = pause trading
        
        # Cache
        self._cache = {}
        self._cache_ttl = 300  # 5 minutes
    
    def get_kelly_fraction(self, symbol: str = None, lookback_trades: int = 50) -> float:
        """
        Calculate Kelly fraction based on historical performance.
        
        Kelly % = W - [(1 - W) / R]
        Where:
            W = Win probability (win rate)
            R = Win/Loss ratio (avg win / avg loss)
        
        Returns:
            float: Kelly fraction (0.0 to 1.0), capped at 0.25 for safety
        """
        trades = self.db.get_all_trades()
        
        # Filter by symbol if specified
        if symbol:
            base = symbol.split('/')[0]
            trades = [t for t in trades if t['symbol'].startswith(base)]
        
        # Get only closed trades
        closed = [t for t in trades if t['status'] == 'CLOSED'][-lookback_trades:]
        
        if len(closed) < 10:
            return 0.05  # Conservative default
        
        wins = [t for t in closed if float(t.get('pnl') or 0) > 0]
        losses = [t for t in closed if float(t.get('pnl') or 0) < 0]
        
        if not wins or not losses:
            return 0.05
        
        # Win probability
        W = len(wins) / len(closed)
        
        # Average win and loss
        avg_win = sum(float(t.get('pnl') or 0) for t in wins) / len(wins)
        avg_loss = abs(sum(float(t.get('pnl') or 0) for t in losses) / len(losses))
        
        if avg_loss == 0:
            return 0.05
        
        # Risk/Reward ratio
        R = avg_win / avg_loss
        
        # Kelly formula
        kelly = W - ((1 - W) / R)
        
        # Use half-Kelly for safety
        kelly = max(0.01, min(kelly * 0.5, 0.25))
        
        return kelly
    
    def get_win_streak(self) -> int:
        """Get current consecutive win streak."""
        trades = self.db.get_all_trades()
        closed = [t for t in trades if t['status'] == 'CLOSED']
        
        if not closed:
            return 0
        
        # Sort by exit time (most recent first)
        sorted_trades = sorted(closed, key=lambda t: t.get('exit_time', ''), reverse=True)
        
        streak = 0
        for trade in sorted_trades:
            if trade.get('pnl', 0) > 0:
                streak += 1
            else:
                break
        
        return streak
    
    def get_daily_drawdown(self) -> float:
        """Calculate today's drawdown as percentage."""
        trades = self.db.get_all_trades()
        today = datetime.now().date()
        
        # Get today's closed trades
        today_trades = []
        for t in trades:
            if t['status'] == 'CLOSED':
                exit_time = t.get('exit_time', '')
                if exit_time:
                    try:
                        exit_date = datetime.fromisoformat(exit_time).date()
                        if exit_date == today:
                            today_trades.append(t)
                    except:
                        pass
        
        if not today_trades:
            return 0.0
        
        # Calculate daily PnL
        daily_pnl = sum(t.get('pnl', 0) for t in today_trades)
        
        # Get starting balance (approximation)
        # This should ideally come from account info
        starting_balance = 10000.0  # Default
        
        if daily_pnl < 0:
            return abs(daily_pnl) / starting_balance
        
        return 0.0
    
    def get_volatility_adjustment(self, df=None) -> float:
        """
        Calculate Volatility Targeting factor using ATR (Average True Range).
        Maintains constant portfolio heat by reducing size when ATR is high.
        """
        if df is None or len(df) < 20 or not all(k in df.columns for k in ['high', 'low', 'close']):
            return 1.0
        
        try:
            # Calculate ATR (14 period)
            high_low = df['high'] - df['low']
            high_close = (df['high'] - df['close'].shift()).abs()
            low_close = (df['low'] - df['close'].shift()).abs()
            
            ranges = pd.concat([high_low, high_close, low_close], axis=1)
            true_range = np.max(ranges, axis=1)
            atr = true_range.rolling(14).mean().iloc[-1]
            
            current_price = df['close'].iloc[-1]
            atr_pct = atr / current_price if current_price > 0 else 0
            
            # Institutional Volatility Targeting:
            # If ATR% is higher than our threshold (e.g., normal market is 2% ATR)
            # We scale down linearly. E.g., if ATR is 6%, we trade 1/3 the normal size.
            target_atr_pct = 0.02
            
            if atr_pct > target_atr_pct:
                adj = target_atr_pct / atr_pct
                # Cap reduction to max 80% decrease so we don't completely halt on spikes unless necessary
                return max(0.2, min(1.0, adj))
            
            return 1.0
        except Exception as e:
            print(f"[SIZER] ATR Volatility calculation failed: {e}")
            return 1.0
    
    def calculate_position_size(self, 
                                 balance: float, 
                                 symbol: str = None,
                                 signal_strength: float = 1.0,
                                 df=None) -> dict:
        """
        Calculate optimal position size with all adjustments.
        
        Args:
            balance: Available balance in USD
            symbol: Trading pair (for symbol-specific stats)
            signal_strength: Multiplier for signal quality (0.5 to 2.0)
            df: DataFrame for volatility calculation
        
        Returns:
            dict: Position size info with breakdown
        """
        result = {
            'position_usd': 0,
            'position_pct': 0,
            'adjustments': [],
            'can_trade': True,
            'reason': ''
        }
        
        # Check drawdown first
        daily_dd = self.get_daily_drawdown()
        
        if daily_dd >= self.daily_dd_pause:
            result['can_trade'] = False
            result['reason'] = f'Daily drawdown {daily_dd:.1%} exceeds {self.daily_dd_pause:.0%} limit'
            result['adjustments'].append(f'❌ Trading paused: {daily_dd:.1%} DD')
            return result
        
        # Start with Kelly fraction
        kelly = self.get_kelly_fraction(symbol)
        base_size = balance * kelly
        result['adjustments'].append(f'Kelly: {kelly:.1%} = ${base_size:.2f}')
        
        # Apply base risk cap
        max_base = balance * self.base_risk_pct
        if base_size > max_base:
            base_size = max_base
            result['adjustments'].append(f'Base cap: {self.base_risk_pct:.0%} = ${base_size:.2f}')
        
        # Win streak bonus (Supreme Mode)
        from src.config import ENABLE_WIN_STREAK_SCALING
        if ENABLE_WIN_STREAK_SCALING:
            streak = self.get_win_streak()
            if streak >= 3:
                streak_bonus = min(streak * self.win_streak_boost, self.max_streak_boost)
                base_size *= (1 + streak_bonus)
                result['adjustments'].append(f'🔥 Win streak x{streak}: +{streak_bonus:.0%}')
        
        # Volatility adjustment
        vol_adj = self.get_volatility_adjustment(df)
        if vol_adj < 1.0:
            base_size *= vol_adj
            result['adjustments'].append(f'⚡ High volatility: -{(1-vol_adj):.0%}')
        
        # Signal strength adjustment
        if signal_strength != 1.0:
            base_size *= signal_strength
            result['adjustments'].append(f'📊 Signal quality: x{signal_strength:.1f}')
        
        # Drawdown reduction
        if daily_dd >= self.daily_dd_reduce:
            base_size *= 0.5
            result['adjustments'].append(f'⚠️ DD protection: -50%')
        elif daily_dd >= self.daily_dd_warning:
            base_size *= 0.75
            result['adjustments'].append(f'⚠️ DD warning: -25%')
        
        # Apply max position cap
        max_position = balance * self.max_position_pct
        if base_size > max_position:
            base_size = max_position
            result['adjustments'].append(f'Max cap: ${max_position:.2f}')
        
        # Apply minimum
        if base_size < self.min_position_usd:
            if balance >= self.min_position_usd:
                base_size = self.min_position_usd
                result['adjustments'].append(f'Min floor: ${self.min_position_usd:.2f}')
            else:
                result['can_trade'] = False
                result['reason'] = f'Balance ${balance:.2f} below minimum ${self.min_position_usd:.2f}'
                return result
        
        result['position_usd'] = round(base_size, 2)
        result['position_pct'] = round(base_size / balance * 100, 2) if balance > 0 else 0
        result['reason'] = 'OK'
        
        return result
    
    def get_stats(self, lookback: int = 50) -> dict:
        """Get summary statistics for position sizing decisions."""
        trades = self.db.get_all_trades()
        closed = [t for t in trades if t['status'] == 'CLOSED'][-lookback:]
        
        if not closed:
            return {'win_rate': 0, 'avg_win': 0, 'avg_loss': 0, 'kelly': 0}
        
        wins = [t for t in closed if t.get('pnl', 0) > 0]
        losses = [t for t in closed if t.get('pnl', 0) < 0]
        
        return {
            'total_trades': len(closed),
            'win_rate': len(wins) / len(closed) if closed else 0,
            'win_streak': self.get_win_streak(),
            'avg_win': sum(t['pnl'] for t in wins) / len(wins) if wins else 0,
            'avg_loss': sum(t['pnl'] for t in losses) / len(losses) if losses else 0,
            'kelly_fraction': self.get_kelly_fraction(),
            'daily_drawdown': self.get_daily_drawdown()
        }
