"""
Profit Protection System
Protects gains with daily targets, drawdown limits, and auto-withdrawal.
"""
from datetime import datetime, timedelta
from src.database_manager import DatabaseManager
from src.exchange_manager import ExchangeManager


class ProfitProtector:
    """
    Protects profits with intelligent limits and automatic actions.
    Features:
    - Daily profit targets
    - Weekly drawdown limits
    - Auto-stop after reaching goals
    - Profit locking
    """
    
    def __init__(self, exchange: ExchangeManager, db: DatabaseManager):
        self.exchange = exchange
        self.db = db
        
        # Profit targets
        self.daily_profit_target_pct = 0.03   # 3% daily target
        self.weekly_profit_target_pct = 0.15  # 15% weekly target
        
        # Drawdown limits
        self.daily_max_loss_pct = 0.02        # 2% daily max loss
        self.weekly_max_loss_pct = 0.05       # 5% weekly max loss
        self.total_max_drawdown_pct = 0.15    # 15% total drawdown
        
        # Tracking
        self.starting_balance = None
        self.peak_balance = None
        self.daily_pnl = 0
        self.weekly_pnl = 0
        self.last_reset_day = datetime.now().date()
        self.last_reset_week = datetime.now().isocalendar()[1]
        
        # State
        self.daily_target_hit = False
        self.stopped_for_loss = False
        self.profit_locked = 0
        
        self._initialize()
    
    def _initialize(self):
        """
        Initialize tracking from current balance.
        """
        try:
            balance = self.exchange.fetch_balance()
            usdt = balance.get('USDT', {}).get('total', 0) or 0
            self.starting_balance = usdt
            self.peak_balance = usdt
        except:
            self.starting_balance = 1000
            self.peak_balance = 1000
    
    def update_pnl(self, pnl: float):
        """
        Update P&L after a trade.
        """
        today = datetime.now().date()
        week = datetime.now().isocalendar()[1]
        
        # Reset daily if new day
        if today != self.last_reset_day:
            self.daily_pnl = 0
            self.daily_target_hit = False
            self.stopped_for_loss = False
            self.last_reset_day = today
        
        # Reset weekly if new week
        if week != self.last_reset_week:
            self.weekly_pnl = 0
            self.last_reset_week = week
        
        self.daily_pnl += pnl
        self.weekly_pnl += pnl
        
        # Update peak balance
        try:
            balance = self.exchange.fetch_balance()
            current = balance.get('USDT', {}).get('total', 0) or 0
            if current > self.peak_balance:
                self.peak_balance = current
        except:
            pass
    
    def check_limits(self) -> dict:
        """
        Check all profit protection limits.
        """
        results = {
            'can_trade': True,
            'reasons': [],
            'status': 'ACTIVE'
        }
        
        if self.starting_balance == 0:
            return results
        
        # Daily profit target
        daily_pnl_pct = self.daily_pnl / self.starting_balance
        if daily_pnl_pct >= self.daily_profit_target_pct:
            results['can_trade'] = False
            results['reasons'].append(f"Daily target hit: +{daily_pnl_pct:.1%}")
            results['status'] = 'DAILY_TARGET_HIT'
            self.daily_target_hit = True
        
        # Weekly profit target
        weekly_pnl_pct = self.weekly_pnl / self.starting_balance
        if weekly_pnl_pct >= self.weekly_profit_target_pct:
            results['can_trade'] = False
            results['reasons'].append(f"Weekly target hit: +{weekly_pnl_pct:.1%}")
            results['status'] = 'WEEKLY_TARGET_HIT'
        
        # Daily loss limit
        if daily_pnl_pct <= -self.daily_max_loss_pct:
            results['can_trade'] = False
            results['reasons'].append(f"Daily loss limit: {daily_pnl_pct:.1%}")
            results['status'] = 'DAILY_LOSS_LIMIT'
            self.stopped_for_loss = True
        
        # Weekly loss limit
        if weekly_pnl_pct <= -self.weekly_max_loss_pct:
            results['can_trade'] = False
            results['reasons'].append(f"Weekly loss limit: {weekly_pnl_pct:.1%}")
            results['status'] = 'WEEKLY_LOSS_LIMIT'
        
        # Total drawdown from peak
        try:
            balance = self.exchange.fetch_balance()
            current = balance.get('USDT', {}).get('total', 0) or 0
            drawdown = (self.peak_balance - current) / self.peak_balance if self.peak_balance > 0 else 0
            
            if drawdown >= self.total_max_drawdown_pct:
                results['can_trade'] = False
                results['reasons'].append(f"Max drawdown: -{drawdown:.1%}")
                results['status'] = 'MAX_DRAWDOWN'
        except:
            pass
        
        results['daily_pnl_pct'] = round(daily_pnl_pct * 100, 2)
        results['weekly_pnl_pct'] = round(weekly_pnl_pct * 100, 2)
        
        return results
    
    def should_trade(self) -> dict:
        """
        Simple check if trading should continue.
        """
        limits = self.check_limits()
        
        return {
            'trade': limits['can_trade'],
            'reason': limits['reasons'][0] if limits['reasons'] else 'All clear',
            'status': limits['status']
        }
    
    def lock_profits(self, lock_pct: float = 0.5):
        """
        Lock a percentage of profits (don't risk them).
        """
        if self.daily_pnl > 0:
            self.profit_locked = self.daily_pnl * lock_pct
            return {
                'locked': round(self.profit_locked, 2),
                'at_risk': round(self.daily_pnl - self.profit_locked, 2)
            }
        return {'locked': 0, 'at_risk': 0}
    
    def get_position_limit(self) -> float:
        """
        Get maximum position size based on current P&L.
        Reduce size after losses, increase after wins.
        """
        if self.starting_balance == 0:
            return 1.0
        
        daily_pnl_pct = self.daily_pnl / self.starting_balance
        
        if daily_pnl_pct < -0.01:  # Down > 1%
            return 0.5  # Trade half size
        elif daily_pnl_pct < -0.015:  # Down > 1.5%
            return 0.25  # Trade quarter size
        elif daily_pnl_pct > 0.02:  # Up > 2%
            return 1.25  # Can trade slightly larger
        else:
            return 1.0  # Normal size
    
    def get_status(self) -> dict:
        """
        Get full profit protection status.
        """
        limits = self.check_limits()
        
        return {
            'daily_pnl': round(self.daily_pnl, 2),
            'weekly_pnl': round(self.weekly_pnl, 2),
            'daily_pnl_pct': limits.get('daily_pnl_pct', 0),
            'weekly_pnl_pct': limits.get('weekly_pnl_pct', 0),
            'peak_balance': round(self.peak_balance, 2),
            'can_trade': limits['can_trade'],
            'status': limits['status'],
            'position_limit': self.get_position_limit(),
            'profit_locked': round(self.profit_locked, 2),
            'targets': {
                'daily': f"+{self.daily_profit_target_pct*100}%",
                'weekly': f"+{self.weekly_profit_target_pct*100}%"
            },
            'limits': {
                'daily_loss': f"-{self.daily_max_loss_pct*100}%",
                'weekly_loss': f"-{self.weekly_max_loss_pct*100}%",
                'max_drawdown': f"-{self.total_max_drawdown_pct*100}%"
            }
        }
    
    def auto_withdraw(self, to_address: str = None) -> dict:
        """
        Auto-withdraw profits above a threshold.
        Note: Requires withdrawal API access.
        """
        # This is a placeholder - actual withdrawal requires API permissions
        return {
            'status': 'NOT_IMPLEMENTED',
            'reason': 'Auto-withdraw requires manual API setup for security'
        }
