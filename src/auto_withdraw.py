"""
Auto Profit Withdrawal
Automatically withdraw profits to secure wallet.
"""
from datetime import datetime, timedelta
from typing import Dict


class AutoWithdrawer:
    """
    Automated profit withdrawal system.
    Features:
    - Daily profit transfer to cold wallet
    - Compound vs withdraw rules
    - Tax-optimized transfers
    """
    
    def __init__(self, exchange=None):
        self.exchange = exchange
        
        # Withdrawal settings
        self.cold_wallet = None    # Set your cold wallet
        self.hot_wallet = None     # Exchange deposit address
        
        # Rules
        self.withdraw_threshold = 100     # Min $100 to withdraw
        self.withdraw_percentage = 0.5    # Withdraw 50% of profits
        self.compound_percentage = 0.5    # Compound 50% of profits
        self.daily_limit = 5000          # Max $5000 per day
        
        # Schedule
        self.withdraw_time = "23:00"      # Daily withdraw time
        self.last_withdraw = None
        
        # History
        self.withdrawals: list = []
        self.total_withdrawn = 0
        
        # Tax settings
        self.tax_reserve_pct = 0.25       # Reserve 25% for taxes
    
    def set_cold_wallet(self, address: str, network: str = 'ethereum'):
        """
        Set cold wallet address for withdrawals.
        """
        self.cold_wallet = {
            'address': address,
            'network': network,
            'set_at': datetime.now().isoformat()
        }
    
    def calculate_profit(self) -> dict:
        """
        Calculate current profits to withdraw.
        """
        try:
            # Get current balance
            balance = self.exchange.fetch_balance()
            current_usd = balance.get('USDT', {}).get('total', 0) or 0
            
            # Get initial/base balance from config or database
            # This would need to be tracked separately
            base_balance = 10000  # Example starting balance
            
            profit = current_usd - base_balance
            
            if profit <= 0:
                return {
                    'profit': 0,
                    'withdrawable': 0,
                    'status': 'NO_PROFIT'
                }
            
            # Calculate amounts
            withdraw_amount = profit * self.withdraw_percentage
            compound_amount = profit * self.compound_percentage
            tax_reserve = profit * self.tax_reserve_pct
            
            return {
                'current_balance': round(current_usd, 2),
                'base_balance': base_balance,
                'total_profit': round(profit, 2),
                'withdraw_amount': round(withdraw_amount, 2),
                'compound_amount': round(compound_amount, 2),
                'tax_reserve': round(tax_reserve, 2),
                'meets_threshold': withdraw_amount >= self.withdraw_threshold
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def execute_withdrawal(self, amount: float = None, 
                          currency: str = 'USDT') -> dict:
        """
        Execute withdrawal to cold wallet.
        """
        if not self.cold_wallet:
            return {'error': 'Cold wallet not set'}
        
        # Calculate amount if not specified
        if amount is None:
            profit_data = self.calculate_profit()
            if 'error' in profit_data:
                return profit_data
            
            amount = profit_data.get('withdraw_amount', 0)
        
        if amount < self.withdraw_threshold:
            return {
                'status': 'SKIPPED',
                'reason': f'Amount ${amount} below threshold ${self.withdraw_threshold}'
            }
        
        # Check daily limit
        today_withdrawn = sum(
            w['amount'] for w in self.withdrawals 
            if w['time'] > (datetime.now() - timedelta(days=1)).isoformat()
        )
        
        if today_withdrawn + amount > self.daily_limit:
            amount = self.daily_limit - today_withdrawn
            if amount <= 0:
                return {
                    'status': 'LIMIT_REACHED',
                    'reason': f'Daily limit of ${self.daily_limit} reached'
                }
        
        try:
            # Execute withdrawal
            result = self.exchange.exchange.withdraw(
                currency,
                amount,
                self.cold_wallet['address'],
                params={'network': self.cold_wallet['network']}
            )
            
            # Record withdrawal
            withdrawal = {
                'id': result.get('id'),
                'amount': amount,
                'currency': currency,
                'address': self.cold_wallet['address'][:20] + '...',
                'time': datetime.now().isoformat(),
                'status': 'COMPLETED'
            }
            
            self.withdrawals.append(withdrawal)
            self.total_withdrawn += amount
            self.last_withdraw = datetime.now()
            
            return {
                'status': 'SUCCESS',
                'withdrawal': withdrawal
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def auto_withdraw_check(self) -> dict:
        """
        Check if auto-withdrawal should happen.
        """
        now = datetime.now()
        
        # Check time
        current_time = now.strftime('%H:%M')
        if current_time != self.withdraw_time:
            return {'action': 'WAIT', 'next_check': self.withdraw_time}
        
        # Check if already withdrawn today
        if self.last_withdraw and self.last_withdraw.date() == now.date():
            return {'action': 'SKIP', 'reason': 'Already withdrawn today'}
        
        # Check profit
        profit = self.calculate_profit()
        if not profit.get('meets_threshold'):
            return {'action': 'SKIP', 'reason': 'Below threshold'}
        
        # Execute
        return self.execute_withdrawal()
    
    def get_withdraw_history(self, days: int = 30) -> list:
        """
        Get withdrawal history.
        """
        cutoff = (datetime.now() - timedelta(days=days)).isoformat()
        return [w for w in self.withdrawals if w['time'] > cutoff]
    
    def get_stats(self) -> dict:
        """
        Get withdrawal statistics.
        """
        total = len(self.withdrawals)
        
        return {
            'total_withdrawals': total,
            'total_withdrawn': round(self.total_withdrawn, 2),
            'last_withdrawal': self.last_withdraw.isoformat() if self.last_withdraw else None,
            'cold_wallet': self.cold_wallet['address'][:20] + '...' if self.cold_wallet else None,
            'settings': {
                'threshold': self.withdraw_threshold,
                'withdraw_pct': f"{self.withdraw_percentage * 100}%",
                'compound_pct': f"{self.compound_percentage * 100}%",
                'daily_limit': self.daily_limit
            }
        }
    
    def set_rules(self, withdraw_pct: float = None, compound_pct: float = None,
                  threshold: float = None, daily_limit: float = None):
        """
        Update withdrawal rules.
        """
        if withdraw_pct is not None:
            self.withdraw_percentage = withdraw_pct
        if compound_pct is not None:
            self.compound_percentage = compound_pct
        if threshold is not None:
            self.withdraw_threshold = threshold
        if daily_limit is not None:
            self.daily_limit = daily_limit
        
        # Ensure percentages sum to <= 1
        total = self.withdraw_percentage + self.compound_percentage
        if total > 1:
            self.compound_percentage = 1 - self.withdraw_percentage
    
    def estimate_tax_liability(self, year: int = None) -> dict:
        """
        Estimate tax liability on withdrawals.
        """
        if year is None:
            year = datetime.now().year
        
        year_withdrawals = [
            w for w in self.withdrawals 
            if datetime.fromisoformat(w['time']).year == year
        ]
        
        total = sum(w['amount'] for w in year_withdrawals)
        estimated_tax = total * self.tax_reserve_pct
        
        return {
            'year': year,
            'total_withdrawn': round(total, 2),
            'estimated_tax_rate': f"{self.tax_reserve_pct * 100}%",
            'estimated_tax': round(estimated_tax, 2),
            'suggestion': 'Consult a tax professional'
        }
