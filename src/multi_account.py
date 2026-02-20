"""
Multi-Account Management
Trade across multiple exchange accounts simultaneously.
"""
import ccxt
from typing import Dict, List
from datetime import datetime


class MultiAccountManager:
    """
    Manages multiple trading accounts across exchanges.
    Features:
    - Trade on multiple accounts simultaneously
    - Different strategies per account
    - Aggregate portfolio view
    """
    
    def __init__(self):
        self.accounts: Dict[str, dict] = {}
        self.active_account = None
    
    def add_account(self, account_id: str, exchange_id: str, 
                    api_key: str, secret: str, name: str = None) -> bool:
        """
        Add a trading account.
        """
        try:
            exchange_class = getattr(ccxt, exchange_id)
            exchange = exchange_class({
                'apiKey': api_key,
                'secret': secret,
                'enableRateLimit': True
            })
            
            # Test connection
            exchange.fetch_balance()
            
            self.accounts[account_id] = {
                'id': account_id,
                'name': name or account_id,
                'exchange_id': exchange_id,
                'exchange': exchange,
                'enabled': True,
                'strategy': 'default',
                'created': datetime.now().isoformat()
            }
            
            print(f"[MULTI-ACCOUNT] Added account: {name or account_id}")
            return True
            
        except Exception as e:
            print(f"[MULTI-ACCOUNT] Failed to add account: {e}")
            return False
    
    def remove_account(self, account_id: str):
        """
        Remove an account.
        """
        if account_id in self.accounts:
            del self.accounts[account_id]
    
    def set_strategy(self, account_id: str, strategy: str):
        """
        Set strategy for an account.
        """
        if account_id in self.accounts:
            self.accounts[account_id]['strategy'] = strategy
    
    def enable_account(self, account_id: str, enabled: bool = True):
        """
        Enable or disable an account.
        """
        if account_id in self.accounts:
            self.accounts[account_id]['enabled'] = enabled
    
    def get_all_balances(self) -> Dict[str, dict]:
        """
        Get balances from all accounts.
        """
        balances = {}
        
        for acc_id, account in self.accounts.items():
            if not account['enabled']:
                continue
            
            try:
                balance = account['exchange'].fetch_balance()
                usdt = balance.get('USDT', {}).get('total', 0) or 0
                
                balances[acc_id] = {
                    'name': account['name'],
                    'exchange': account['exchange_id'],
                    'usdt': round(usdt, 2),
                    'strategy': account['strategy']
                }
            except Exception as e:
                balances[acc_id] = {'error': str(e)}
        
        return balances
    
    def get_total_balance(self) -> float:
        """
        Get combined balance across all accounts.
        """
        balances = self.get_all_balances()
        return sum(b.get('usdt', 0) for b in balances.values() if 'error' not in b)
    
    def execute_on_all(self, symbol: str, side: str, amount_pct: float = 1.0):
        """
        Execute trade on all enabled accounts.
        """
        results = {}
        
        for acc_id, account in self.accounts.items():
            if not account['enabled']:
                continue
            
            try:
                # Get balance and calculate amount
                balance = account['exchange'].fetch_balance()
                usdt = balance.get('USDT', {}).get('free', 0) or 0
                
                if usdt < 10:
                    results[acc_id] = {'status': 'SKIPPED', 'reason': 'Insufficient balance'}
                    continue
                
                # Get price
                ticker = account['exchange'].fetch_ticker(symbol)
                price = ticker['last']
                
                # Calculate amount
                trade_usd = usdt * amount_pct * 0.1  # 10% of available
                amount = trade_usd / price
                
                # Execute
                order = account['exchange'].create_market_order(symbol, side, amount)
                
                results[acc_id] = {
                    'status': 'EXECUTED',
                    'order_id': order.get('id'),
                    'amount': amount,
                    'price': price
                }
                
            except Exception as e:
                results[acc_id] = {'status': 'FAILED', 'error': str(e)}
        
        return results
    
    def execute_on_account(self, account_id: str, symbol: str, side: str, 
                           amount: float) -> dict:
        """
        Execute trade on specific account.
        """
        if account_id not in self.accounts:
            return {'error': 'Account not found'}
        
        account = self.accounts[account_id]
        
        try:
            order = account['exchange'].create_market_order(symbol, side, amount)
            return {
                'status': 'EXECUTED',
                'order': order
            }
        except Exception as e:
            return {'status': 'FAILED', 'error': str(e)}
    
    def get_aggregate_positions(self) -> List[dict]:
        """
        Get all positions across all accounts.
        """
        all_positions = []
        
        for acc_id, account in self.accounts.items():
            if not account['enabled']:
                continue
            
            try:
                balance = account['exchange'].fetch_balance()
                
                for asset, data in balance.items():
                    if isinstance(data, dict) and data.get('total', 0) > 0:
                        if asset not in ['USDT', 'USD', 'BUSD']:
                            all_positions.append({
                                'account': acc_id,
                                'asset': asset,
                                'amount': data['total'],
                                'exchange': account['exchange_id']
                            })
            except:
                continue
        
        return all_positions
    
    def get_account_summary(self) -> dict:
        """
        Get summary of all accounts.
        """
        balances = self.get_all_balances()
        
        return {
            'total_accounts': len(self.accounts),
            'enabled_accounts': sum(1 for a in self.accounts.values() if a['enabled']),
            'total_balance_usd': self.get_total_balance(),
            'accounts': balances
        }
