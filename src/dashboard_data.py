"""
Enhanced Dashboard Data Provider
Provides data for the upgraded Streamlit dashboard.
"""
from datetime import datetime, timedelta
from src.database_manager import DatabaseManager
from src.exchange_manager import ExchangeManager


class DashboardDataProvider:
    """
    Provides all data needed for the enhanced trading dashboard.
    """
    
    def __init__(self, exchange: ExchangeManager, db: DatabaseManager):
        self.exchange = exchange
        self.db = db
    
    def get_pnl_chart_data(self, days: int = 30) -> dict:
        """
        Get P&L data for chart visualization.
        """
        trades = self.db.get_all_trades()
        closed = [t for t in trades if t['status'] == 'CLOSED']
        
        # Group by date
        pnl_by_date = {}
        
        for trade in closed:
            exit_time = trade.get('exit_time', '')
            if exit_time:
                try:
                    date = datetime.fromisoformat(exit_time).date()
                    pnl = trade.get('pnl', 0)
                    pnl_by_date[str(date)] = pnl_by_date.get(str(date), 0) + pnl
                except:
                    continue
        
        # Create cumulative P&L
        dates = sorted(pnl_by_date.keys())
        daily_pnl = [pnl_by_date[d] for d in dates]
        cumulative = []
        total = 0
        for pnl in daily_pnl:
            total += pnl
            cumulative.append(total)
        
        return {
            'dates': dates,
            'daily_pnl': daily_pnl,
            'cumulative_pnl': cumulative
        }
    
    def get_trade_journal(self, limit: int = 50) -> list:
        """
        Get trade journal entries with details.
        """
        trades = self.db.get_all_trades()
        closed = [t for t in trades if t['status'] == 'CLOSED'][-limit:]
        
        journal = []
        for trade in closed:
            entry = {
                'id': trade.get('id', ''),
                'symbol': trade['symbol'],
                'type': trade.get('type', 'BUY'),
                'entry_price': trade['entry_price'],
                'exit_price': trade.get('exit_price', 0),
                'amount': trade['amount'],
                'pnl': trade.get('pnl', 0),
                'pnl_pct': ((trade.get('exit_price', 0) - trade['entry_price']) / trade['entry_price'] * 100) if trade['entry_price'] > 0 else 0,
                'entry_time': trade.get('entry_time', ''),
                'exit_time': trade.get('exit_time', ''),
                'reason': trade.get('reason', ''),
                'exit_reason': trade.get('exit_reason', '')
            }
            journal.append(entry)
        
        return journal
    
    def get_strategy_performance(self) -> dict:
        """
        Compare performance of different strategies/reasons.
        """
        trades = self.db.get_all_trades()
        closed = [t for t in trades if t['status'] == 'CLOSED']
        
        strategies = {}
        
        for trade in closed:
            reason = trade.get('reason', 'Unknown')
            # Extract strategy from reason
            if 'BOS' in reason:
                strat = 'Break of Structure'
            elif 'FVG' in reason:
                strat = 'Fair Value Gap'
            elif 'Support' in reason:
                strat = 'Support/Resistance'
            elif 'EMA' in reason:
                strat = 'EMA Crossover'
            else:
                strat = 'Other'
            
            if strat not in strategies:
                strategies[strat] = {'trades': 0, 'wins': 0, 'pnl': 0}
            
            strategies[strat]['trades'] += 1
            strategies[strat]['pnl'] += trade.get('pnl', 0)
            if trade.get('pnl', 0) > 0:
                strategies[strat]['wins'] += 1
        
        # Calculate win rates
        for strat in strategies:
            total = strategies[strat]['trades']
            strategies[strat]['win_rate'] = (strategies[strat]['wins'] / total * 100) if total > 0 else 0
        
        return strategies
    
    def get_symbol_performance(self) -> dict:
        """
        Get performance breakdown by symbol.
        """
        trades = self.db.get_all_trades()
        closed = [t for t in trades if t['status'] == 'CLOSED']
        
        symbols = {}
        
        for trade in closed:
            symbol = trade['symbol']
            
            if symbol not in symbols:
                symbols[symbol] = {'trades': 0, 'wins': 0, 'pnl': 0}
            
            symbols[symbol]['trades'] += 1
            symbols[symbol]['pnl'] += trade.get('pnl', 0)
            if trade.get('pnl', 0) > 0:
                symbols[symbol]['wins'] += 1
        
        # Calculate win rates
        for sym in symbols:
            total = symbols[sym]['trades']
            symbols[sym]['win_rate'] = (symbols[sym]['wins'] / total * 100) if total > 0 else 0
        
        # Sort by P&L
        sorted_symbols = dict(sorted(symbols.items(), key=lambda x: x[1]['pnl'], reverse=True))
        
        return sorted_symbols
    
    def get_hourly_performance(self) -> dict:
        """
        Analyze performance by hour of day.
        """
        trades = self.db.get_all_trades()
        closed = [t for t in trades if t['status'] == 'CLOSED']
        
        hourly = {i: {'trades': 0, 'pnl': 0} for i in range(24)}
        
        for trade in closed:
            entry_time = trade.get('entry_time', '')
            if entry_time:
                try:
                    hour = datetime.fromisoformat(entry_time).hour
                    hourly[hour]['trades'] += 1
                    hourly[hour]['pnl'] += trade.get('pnl', 0)
                except:
                    continue
        
        return hourly
    
    def get_dashboard_summary(self) -> dict:
        """
        Get complete dashboard summary.
        """
        trades = self.db.get_all_trades()
        open_trades = [t for t in trades if t['status'] == 'OPEN']
        closed = [t for t in trades if t['status'] == 'CLOSED']
        
        # Balance
        try:
            balance = self.exchange.fetch_balance()
            usdt = balance.get('USDT', {}).get('free', 0) or 0
        except:
            usdt = 0
        
        # P&L
        total_pnl = sum(t.get('pnl', 0) for t in closed)
        
        # Today's P&L
        today = datetime.now().date()
        today_pnl = sum(
            t.get('pnl', 0) for t in closed 
            if t.get('exit_time') and datetime.fromisoformat(t['exit_time']).date() == today
        )
        
        # Win rate
        wins = sum(1 for t in closed if t.get('pnl', 0) > 0)
        win_rate = (wins / len(closed) * 100) if closed else 0
        
        return {
            'balance': round(usdt, 2),
            'total_pnl': round(total_pnl, 2),
            'today_pnl': round(today_pnl, 2),
            'open_positions': len(open_trades),
            'total_trades': len(closed),
            'win_rate': round(win_rate, 1),
            'best_trade': max((t.get('pnl', 0) for t in closed), default=0),
            'worst_trade': min((t.get('pnl', 0) for t in closed), default=0)
        }
    
    def get_risk_metrics(self) -> dict:
        """
        Get advanced risk metrics.
        """
        trades = self.db.get_all_trades()
        closed = [t for t in trades if t['status'] == 'CLOSED']
        
        if not closed:
            return {}
        
        pnls = [t.get('pnl', 0) for t in closed]
        
        # Calculate metrics
        wins = [p for p in pnls if p > 0]
        losses = [p for p in pnls if p < 0]
        
        avg_win = sum(wins) / len(wins) if wins else 0
        avg_loss = abs(sum(losses) / len(losses)) if losses else 1
        
        profit_factor = sum(wins) / abs(sum(losses)) if losses and sum(losses) != 0 else 999
        
        # Sharpe ratio (simplified)
        import numpy as np
        returns = np.array(pnls)
        sharpe = (np.mean(returns) / np.std(returns)) * np.sqrt(252) if np.std(returns) > 0 else 0
        
        # Max drawdown
        cumulative = np.cumsum(returns)
        peak = np.maximum.accumulate(cumulative)
        drawdown = peak - cumulative
        max_dd = np.max(drawdown)
        
        return {
            'profit_factor': round(profit_factor, 2),
            'sharpe_ratio': round(sharpe, 2),
            'max_drawdown': round(max_dd, 2),
            'avg_win': round(avg_win, 2),
            'avg_loss': round(avg_loss, 2),
            'risk_reward': round(avg_win / avg_loss, 2) if avg_loss > 0 else 0,
            'expectancy': round((len(wins)/len(pnls) * avg_win) - (len(losses)/len(pnls) * avg_loss), 2) if pnls else 0
        }
