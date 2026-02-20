"""
Automated Tax Reporting
Tracks cost basis and generates tax reports for crypto trades.
"""
import csv
import json
from datetime import datetime
from src.database_manager import DatabaseManager


class TaxReporter:
    """
    Generates tax reports for cryptocurrency trading.
    Supports FIFO, LIFO, and HIFO accounting methods.
    """
    
    def __init__(self, db: DatabaseManager = None):
        self.db = db or DatabaseManager()
        
        # Tax settings
        self.accounting_method = 'FIFO'  # FIFO, LIFO, HIFO
        self.tax_year = datetime.now().year
        
        # Cost basis tracking
        self.holdings = {}  # symbol -> list of {amount, cost, date}
    
    def load_trades(self):
        """
        Load all trades and build cost basis.
        """
        trades = self.db.get_all_trades()
        
        self.holdings = {}
        
        for trade in sorted(trades, key=lambda t: t.get('entry_time', '')):
            symbol = trade['symbol']
            base = symbol.split('/')[0]
            
            if base not in self.holdings:
                self.holdings[base] = []
            
            if trade.get('type', 'BUY') == 'BUY' and trade['status'] in ['OPEN', 'CLOSED']:
                # Add to holdings
                self.holdings[base].append({
                    'amount': trade['amount'],
                    'cost_per_unit': trade['entry_price'],
                    'total_cost': trade['amount'] * trade['entry_price'],
                    'date': trade.get('entry_time', ''),
                    'trade_id': trade.get('id', '')
                })
    
    def calculate_gain_loss(self, symbol: str, amount: float, 
                            sell_price: float, sell_date: str) -> dict:
        """
        Calculate capital gain/loss for a sale using specified method.
        """
        base = symbol.split('/')[0]
        
        if base not in self.holdings or not self.holdings[base]:
            return {'error': 'No holdings found'}
        
        # Sort holdings based on method
        if self.accounting_method == 'FIFO':
            lots = sorted(self.holdings[base], key=lambda x: x['date'])
        elif self.accounting_method == 'LIFO':
            lots = sorted(self.holdings[base], key=lambda x: x['date'], reverse=True)
        else:  # HIFO - highest in, first out
            lots = sorted(self.holdings[base], key=lambda x: x['cost_per_unit'], reverse=True)
        
        remaining = amount
        total_cost_basis = 0
        lots_used = []
        
        for lot in lots:
            if remaining <= 0:
                break
            
            use_amount = min(remaining, lot['amount'])
            cost_basis = use_amount * lot['cost_per_unit']
            
            total_cost_basis += cost_basis
            remaining -= use_amount
            
            lots_used.append({
                'amount': use_amount,
                'cost_per_unit': lot['cost_per_unit'],
                'date_acquired': lot['date'],
                'cost_basis': cost_basis
            })
            
            # Update lot
            lot['amount'] -= use_amount
        
        # Remove empty lots
        self.holdings[base] = [l for l in self.holdings[base] if l['amount'] > 0]
        
        proceeds = amount * sell_price
        gain_loss = proceeds - total_cost_basis
        
        # Determine short/long term
        if lots_used:
            first_lot_date = lots_used[0]['date_acquired']
            try:
                acquired = datetime.fromisoformat(first_lot_date.replace('Z', '+00:00'))
                sold = datetime.fromisoformat(sell_date.replace('Z', '+00:00'))
                days_held = (sold - acquired).days
                term = 'LONG' if days_held > 365 else 'SHORT'
            except:
                term = 'SHORT'
        else:
            term = 'SHORT'
        
        return {
            'symbol': symbol,
            'amount': amount,
            'proceeds': round(proceeds, 2),
            'cost_basis': round(total_cost_basis, 2),
            'gain_loss': round(gain_loss, 2),
            'term': term,
            'sell_date': sell_date,
            'lots_used': lots_used
        }
    
    def generate_tax_report(self, year: int = None) -> dict:
        """
        Generate full tax report for a year.
        """
        year = year or self.tax_year
        
        # Load and process trades
        self.load_trades()
        
        trades = self.db.get_all_trades()
        closed = [t for t in trades if t['status'] == 'CLOSED']
        
        # Filter by year
        year_trades = []
        for trade in closed:
            exit_time = trade.get('exit_time', '')
            if exit_time:
                try:
                    trade_year = datetime.fromisoformat(exit_time).year
                    if trade_year == year:
                        year_trades.append(trade)
                except:
                    continue
        
        # Calculate gains/losses
        transactions = []
        total_short_term = 0
        total_long_term = 0
        
        for trade in year_trades:
            result = self.calculate_gain_loss(
                trade['symbol'],
                trade['amount'],
                trade.get('exit_price', trade['entry_price']),
                trade.get('exit_time', '')
            )
            
            if 'error' not in result:
                transactions.append(result)
                
                if result['term'] == 'SHORT':
                    total_short_term += result['gain_loss']
                else:
                    total_long_term += result['gain_loss']
        
        return {
            'year': year,
            'total_transactions': len(transactions),
            'short_term_gain_loss': round(total_short_term, 2),
            'long_term_gain_loss': round(total_long_term, 2),
            'total_gain_loss': round(total_short_term + total_long_term, 2),
            'accounting_method': self.accounting_method,
            'transactions': transactions
        }
    
    def export_to_csv(self, year: int = None, filename: str = None) -> str:
        """
        Export tax report to CSV file.
        """
        year = year or self.tax_year
        filename = filename or f'tax_report_{year}.csv'
        
        report = self.generate_tax_report(year)
        
        with open(filename, 'w', newline='') as f:
            writer = csv.writer(f)
            
            # Header
            writer.writerow([
                'Symbol', 'Amount', 'Date Acquired', 'Date Sold',
                'Proceeds', 'Cost Basis', 'Gain/Loss', 'Term'
            ])
            
            for tx in report['transactions']:
                acquired = tx['lots_used'][0]['date_acquired'] if tx['lots_used'] else ''
                writer.writerow([
                    tx['symbol'],
                    tx['amount'],
                    acquired,
                    tx['sell_date'],
                    tx['proceeds'],
                    tx['cost_basis'],
                    tx['gain_loss'],
                    tx['term']
                ])
            
            # Summary
            writer.writerow([])
            writer.writerow(['Summary'])
            writer.writerow(['Short Term Gain/Loss', report['short_term_gain_loss']])
            writer.writerow(['Long Term Gain/Loss', report['long_term_gain_loss']])
            writer.writerow(['Total Gain/Loss', report['total_gain_loss']])
        
        return filename
    
    def export_for_koinly(self, year: int = None) -> str:
        """
        Export in Koinly-compatible format.
        """
        year = year or self.tax_year
        filename = f'koinly_import_{year}.csv'
        
        trades = self.db.get_all_trades()
        
        with open(filename, 'w', newline='') as f:
            writer = csv.writer(f)
            
            # Koinly header
            writer.writerow([
                'Date', 'Sent Amount', 'Sent Currency', 'Received Amount',
                'Received Currency', 'Fee Amount', 'Fee Currency',
                'Net Worth Amount', 'Net Worth Currency', 'Label', 'Description', 'TxHash'
            ])
            
            for trade in trades:
                symbol = trade['symbol']
                base, quote = symbol.split('/')
                
                if trade.get('type', 'BUY') == 'BUY':
                    sent_amount = trade['amount'] * trade['entry_price']
                    sent_currency = quote
                    received_amount = trade['amount']
                    received_currency = base
                else:
                    sent_amount = trade['amount']
                    sent_currency = base
                    received_amount = trade['amount'] * trade.get('exit_price', trade['entry_price'])
                    received_currency = quote
                
                writer.writerow([
                    trade.get('entry_time', ''),
                    sent_amount,
                    sent_currency,
                    received_amount,
                    received_currency,
                    '',  # Fee
                    '',
                    '',
                    '',
                    'trade',
                    '',
                    ''
                ])
        
        return filename
    
    def get_unrealized_gains(self) -> dict:
        """
        Calculate unrealized gains on current holdings.
        """
        self.load_trades()
        
        unrealized = []
        total = 0
        
        for symbol, lots in self.holdings.items():
            if not lots:
                continue
            
            total_amount = sum(l['amount'] for l in lots)
            total_cost = sum(l['total_cost'] for l in lots)
            avg_cost = total_cost / total_amount if total_amount > 0 else 0
            
            # Get current price (simplified)
            current_price = avg_cost * 1.1  # Placeholder
            
            current_value = total_amount * current_price
            unrealized_gain = current_value - total_cost
            
            unrealized.append({
                'symbol': symbol,
                'amount': round(total_amount, 6),
                'cost_basis': round(total_cost, 2),
                'current_value': round(current_value, 2),
                'unrealized_gain': round(unrealized_gain, 2)
            })
            
            total += unrealized_gain
        
        return {
            'holdings': unrealized,
            'total_unrealized': round(total, 2)
        }
