"""
Paper Trading Mode
Full simulation without real money.
"""
from datetime import datetime
from typing import Dict, List
import json
import os


class PaperTrader:
    """
    Paper trading simulator for risk-free strategy testing.
    Features:
    - Simulated order execution
    - Virtual balance tracking
    - Full trade history
    - Performance analytics
    """
    
    def __init__(self, exchange=None, initial_balance: float = 10000):
        self.exchange = exchange  # For price data only
        
        # Virtual portfolio
        self.balance = {'USDT': initial_balance}
        self.initial_balance = initial_balance
        
        # Positions
        self.positions: Dict[str, dict] = {}
        
        # Trade history
        self.trades: List[dict] = []
        
        # Open orders
        self.orders: List[dict] = []
        
        # Settings
        self.slippage = 0.001  # 0.1% simulated slippage
        self.fee = 0.001      # 0.1% trading fee
        
        # Stats
        self.stats = {
            'total_trades': 0,
            'winning_trades': 0,
            'total_pnl': 0,
            'max_drawdown': 0,
            'peak_balance': initial_balance
        }
        
        # Data file
        self.data_file = 'paper_trading_data.json'
    
    def get_price(self, symbol: str) -> float:
        """
        Get current price from exchange.
        """
        try:
            ticker = self.exchange.exchange.fetch_ticker(symbol)
            return ticker['last']
        except:
            return 0
    
    def buy(self, symbol: str, amount_usd: float) -> dict:
        """
        Execute paper buy order.
        """
        price = self.get_price(symbol)
        if price <= 0:
            return {'error': 'Could not get price'}
        
        # Apply slippage (worse price for buyer)
        exec_price = price * (1 + self.slippage)
        
        # Calculate amount after fees
        fee_amount = amount_usd * self.fee
        net_amount_usd = amount_usd - fee_amount
        amount = net_amount_usd / exec_price
        
        # Check balance
        if self.balance.get('USDT', 0) < amount_usd:
            return {'error': 'Insufficient balance'}
        
        # Execute
        self.balance['USDT'] -= amount_usd
        
        base = symbol.split('/')[0]
        if base not in self.balance:
            self.balance[base] = 0
        self.balance[base] += amount
        
        # Track position
        if symbol not in self.positions:
            self.positions[symbol] = {
                'amount': 0,
                'avg_price': 0,
                'cost_basis': 0
            }
        
        pos = self.positions[symbol]
        total_cost = pos['cost_basis'] + net_amount_usd
        total_amount = pos['amount'] + amount
        pos['amount'] = total_amount
        pos['avg_price'] = total_cost / total_amount if total_amount > 0 else 0
        pos['cost_basis'] = total_cost
        
        trade = {
            'type': 'BUY',
            'symbol': symbol,
            'amount': amount,
            'price': exec_price,
            'value': net_amount_usd,
            'fee': fee_amount,
            'time': datetime.now().isoformat()
        }
        self.trades.append(trade)
        self.stats['total_trades'] += 1
        
        self._save()
        
        return {
            'success': True,
            'trade': trade,
            'balance': self.balance.copy()
        }
    
    def sell(self, symbol: str, amount: float = None, 
             sell_all: bool = False) -> dict:
        """
        Execute paper sell order.
        """
        base = symbol.split('/')[0]
        
        if sell_all:
            amount = self.balance.get(base, 0)
        
        if not amount or amount <= 0:
            return {'error': 'No amount specified'}
        
        if self.balance.get(base, 0) < amount:
            return {'error': 'Insufficient balance'}
        
        price = self.get_price(symbol)
        if price <= 0:
            return {'error': 'Could not get price'}
        
        # Apply slippage (worse price for seller)
        exec_price = price * (1 - self.slippage)
        
        # Calculate proceeds after fees
        gross_value = amount * exec_price
        fee_amount = gross_value * self.fee
        net_value = gross_value - fee_amount
        
        # Execute
        self.balance[base] -= amount
        self.balance['USDT'] += net_value
        
        # Calculate P&L
        pos = self.positions.get(symbol, {})
        if pos:
            cost = pos['avg_price'] * amount
            pnl = net_value - cost
            
            pos['amount'] -= amount
            if pos['amount'] <= 0:
                del self.positions[symbol]
            
            # Update stats
            self.stats['total_pnl'] += pnl
            if pnl > 0:
                self.stats['winning_trades'] += 1
        else:
            pnl = 0
        
        trade = {
            'type': 'SELL',
            'symbol': symbol,
            'amount': amount,
            'price': exec_price,
            'value': net_value,
            'fee': fee_amount,
            'pnl': round(pnl, 2),
            'time': datetime.now().isoformat()
        }
        self.trades.append(trade)
        self.stats['total_trades'] += 1
        
        # Update peak and drawdown
        total = self.get_total_value()
        if total > self.stats['peak_balance']:
            self.stats['peak_balance'] = total
        
        drawdown = (self.stats['peak_balance'] - total) / self.stats['peak_balance']
        if drawdown > self.stats['max_drawdown']:
            self.stats['max_drawdown'] = drawdown
        
        self._save()
        
        return {
            'success': True,
            'trade': trade,
            'pnl': round(pnl, 2),
            'balance': self.balance.copy()
        }
    
    def get_total_value(self) -> float:
        """
        Get total portfolio value in USDT.
        """
        total = self.balance.get('USDT', 0)
        
        for asset, amount in self.balance.items():
            if asset != 'USDT' and amount > 0:
                price = self.get_price(f"{asset}/USDT")
                total += amount * price
        
        return round(total, 2)
    
    def get_portfolio(self) -> dict:
        """
        Get current portfolio.
        """
        portfolio = []
        
        for asset, amount in self.balance.items():
            if amount > 0:
                if asset == 'USDT':
                    portfolio.append({
                        'asset': 'USDT',
                        'amount': round(amount, 2),
                        'value': round(amount, 2)
                    })
                else:
                    price = self.get_price(f"{asset}/USDT")
                    value = amount * price
                    
                    pos = self.positions.get(f"{asset}/USDT", {})
                    pnl = value - pos.get('cost_basis', 0)
                    
                    portfolio.append({
                        'asset': asset,
                        'amount': round(amount, 6),
                        'price': round(price, 4),
                        'value': round(value, 2),
                        'pnl': round(pnl, 2)
                    })
        
        return {
            'assets': portfolio,
            'total_value': self.get_total_value()
        }
    
    def get_performance(self) -> dict:
        """
        Get performance metrics.
        """
        total_value = self.get_total_value()
        total_return = (total_value - self.initial_balance) / self.initial_balance * 100
        
        win_rate = 0
        if self.stats['total_trades'] > 0:
            win_rate = self.stats['winning_trades'] / self.stats['total_trades'] * 100
        
        return {
            'initial_balance': self.initial_balance,
            'current_value': total_value,
            'total_return_pct': round(total_return, 2),
            'total_pnl': round(self.stats['total_pnl'], 2),
            'total_trades': self.stats['total_trades'],
            'winning_trades': self.stats['winning_trades'],
            'win_rate': round(win_rate, 1),
            'max_drawdown': round(self.stats['max_drawdown'] * 100, 2),
            'peak_balance': round(self.stats['peak_balance'], 2)
        }
    
    def get_trade_history(self, limit: int = 50) -> List[dict]:
        """
        Get recent trade history.
        """
        return self.trades[-limit:]
    
    def reset(self, initial_balance: float = None):
        """
        Reset paper trading account.
        """
        self.balance = {'USDT': initial_balance or self.initial_balance}
        self.initial_balance = initial_balance or self.initial_balance
        self.positions = {}
        self.trades = []
        self.stats = {
            'total_trades': 0,
            'winning_trades': 0,
            'total_pnl': 0,
            'max_drawdown': 0,
            'peak_balance': self.initial_balance
        }
        self._save()
    
    def _save(self):
        """
        Save state to file.
        """
        try:
            data = {
                'balance': self.balance,
                'positions': self.positions,
                'trades': self.trades,
                'stats': self.stats,
                'initial_balance': self.initial_balance
            }
            with open(self.data_file, 'w') as f:
                json.dump(data, f)
        except:
            pass
    
    def load(self):
        """
        Load state from file.
        """
        try:
            if os.path.exists(self.data_file):
                with open(self.data_file, 'r') as f:
                    data = json.load(f)
                    self.balance = data.get('balance', {'USDT': 10000})
                    self.positions = data.get('positions', {})
                    self.trades = data.get('trades', [])
                    self.stats = data.get('stats', self.stats)
                    self.initial_balance = data.get('initial_balance', 10000)
        except:
            pass
