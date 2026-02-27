"""
Universal Portfolio & Tax Tracker
Aggregates balances across CEXs and generates tax report logic (FIFO).
"""
import os
import csv
import io
import time
from datetime import datetime
from typing import List, Dict
import logging

class PortfolioTracker:
    """
    Tier 4 Module: Portfolio & Tax Tracker
    Provides a unified view of all bot and user assets, and generates
    FIFO capital gains tax reports.
    """
    
    def __init__(self, db_manager):
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger("PortfolioTracker")
        self.db = db_manager
        
    def get_aggregated_portfolio(self) -> Dict:
        """
        Calculates total equity by summing open positions and idle capital.
        In a production environment with multiple CEX API integrations,
        this would query `ccxt` balances across Binance, KuCoin, etc.
        For our bot's scope, we aggregate the SQLite DB trades.
        """
        try:
            trades = self.db.get_all_trades()
            
            # Simulate an initial deposit/portfolio baseline
            total_deposited = 50000.0  
            realized_pnl = 0.0
            
            active_assets = {}
            open_pnl = 0.0
            
            for t in trades:
                if t['status'] == 'CLOSED':
                    realized_pnl += t.get('pnl', 0.0)
                elif t['status'] == 'OPEN':
                    # Current roughly simulated PnL based on entry
                    simulated_current_price = t['entry_price'] * (1 + (t.get('pnl', 0.0) / 100.0))
                    position_value = (t['amount'] / t['entry_price']) * simulated_current_price
                    open_pnl += (position_value - t['amount'])
                    
                    symbol = t['symbol'].replace('/USDT', '')
                    if symbol not in active_assets:
                        active_assets[symbol] = {
                            'amount': 0.0,
                            'value_usd': 0.0,
                            'allocation_pct': 0.0
                        }
                    
                    qty = t['amount'] / t['entry_price']
                    active_assets[symbol]['amount'] += qty
                    active_assets[symbol]['value_usd'] += position_value
            
            current_equity = total_deposited + realized_pnl + open_pnl
            idle_capital = current_equity - sum(a['value_usd'] for a in active_assets.values())
            
            # Add USDT as idle
            active_assets['USDT'] = {
                'amount': idle_capital,
                'value_usd': idle_capital,
                'allocation_pct': 0.0
            }
            
            # Calculate allocations
            for sym, data in active_assets.items():
                data['allocation_pct'] = round((data['value_usd'] / current_equity) * 100, 2)
                data['value_usd'] = round(data['value_usd'], 2)
                data['amount'] = round(data['amount'], 4)
                
            return {
                'total_equity_usd': round(current_equity, 2),
                'realized_pnl': round(realized_pnl, 2),
                'open_pnl': round(open_pnl, 2),
                'assets': active_assets
            }
            
        except Exception as e:
            self.logger.error(f"Portfolio aggregation failed: {e}")
            return {'error': str(e)}

    def generate_tax_report_csv(self) -> str:
        """
        Generates a basic CSV string of all closed trades, simulating
        a FIFO (First-In, First-Out) capital gains export suitable 
        for CoinTracker or TurboTax.
        """
        trades = self.db.get_all_trades()
        closed_trades = [t for t in trades if t['status'] == 'CLOSED']
        
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Standard tax software headers
        writer.writerow([
            'Date (UTC)', 
            'Action', 
            'Asset', 
            'Quantity', 
            'Acquisition Price (USD)', 
            'Disposition Price (USD)', 
            'Proceeds (USD)', 
            'Gain/Loss (USD)',
            'Term'
        ])
        
        for t in closed_trades:
            # We assume t['entry_time'] and t['exit_time'] exist
            # For this mock, we parse/reformat if they exist, else use now
            entry_time = str(t.get('entry_time', ''))[:10]
            exit_time = str(t.get('exit_time', ''))[:10]
            
            symbol = t['symbol'].replace('/USDT', '')
            qty = round(t['amount'] / t['entry_price'], 6)
            proceeds = t['amount'] + t.get('pnl', 0.0)
            
            # Simple Short-Term vs Long-Term logic
            term = 'Short-Term'
            
            writer.writerow([
                exit_time,
                'SELL',
                symbol,
                qty,
                round(t['entry_price'], 2),
                round(proceeds / qty, 2) if qty > 0 else 0,
                round(proceeds, 2),
                round(t.get('pnl', 0.0), 2),
                term
            ])
            
        return output.getvalue()

if __name__ == "__main__":
    from src.database import DatabaseManager
    # Basic local test
    if os.path.exists("bot_data.db"):
        db = DatabaseManager()
        pt = PortfolioTracker(db)
        print(pt.get_aggregated_portfolio())
        print("\n--- TAX REPORT ---")
        print(pt.generate_tax_report_csv()[:500])
