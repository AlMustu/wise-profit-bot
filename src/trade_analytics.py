"""
Advanced Trade Analytics
Detailed P&L attribution and performance analysis.
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import List, Dict


class TradeAnalytics:
    """
    Advanced trade analytics and attribution.
    Features:
    - P&L attribution
    - Performance heatmaps
    - Strategy correlation
    """
    
    def __init__(self, db=None):
        self.db = db
        self.trades: List[dict] = []
    
    def add_trade(self, trade: dict):
        """
        Add a trade for analysis.
        """
        if 'timestamp' not in trade:
            trade['timestamp'] = datetime.now().isoformat()
        
        self.trades.append(trade)
    
    def get_pnl_attribution(self) -> dict:
        """
        Attribute P&L by various factors.
        """
        if not self.trades:
            return {'total_pnl': 0}
        
        # By symbol
        by_symbol = {}
        for trade in self.trades:
            symbol = trade.get('symbol', 'UNKNOWN')
            pnl = trade.get('pnl', 0)
            
            if symbol not in by_symbol:
                by_symbol[symbol] = {'pnl': 0, 'trades': 0, 'wins': 0}
            
            by_symbol[symbol]['pnl'] += pnl
            by_symbol[symbol]['trades'] += 1
            if pnl > 0:
                by_symbol[symbol]['wins'] += 1
        
        # By strategy
        by_strategy = {}
        for trade in self.trades:
            strategy = trade.get('strategy', 'DEFAULT')
            pnl = trade.get('pnl', 0)
            
            if strategy not in by_strategy:
                by_strategy[strategy] = {'pnl': 0, 'trades': 0}
            
            by_strategy[strategy]['pnl'] += pnl
            by_strategy[strategy]['trades'] += 1
        
        # By time of day
        by_hour = {i: 0 for i in range(24)}
        for trade in self.trades:
            try:
                hour = datetime.fromisoformat(trade['timestamp']).hour
                by_hour[hour] += trade.get('pnl', 0)
            except:
                pass
        
        # By day of week
        by_day = {i: 0 for i in range(7)}
        for trade in self.trades:
            try:
                day = datetime.fromisoformat(trade['timestamp']).weekday()
                by_day[day] += trade.get('pnl', 0)
            except:
                pass
        
        total_pnl = sum(t.get('pnl', 0) for t in self.trades)
        
        return {
            'total_pnl': round(total_pnl, 2),
            'total_trades': len(self.trades),
            'by_symbol': {k: {'pnl': round(v['pnl'], 2), 'trades': v['trades'], 
                             'win_rate': round(v['wins']/v['trades']*100, 1) if v['trades'] > 0 else 0}
                         for k, v in by_symbol.items()},
            'by_strategy': {k: {'pnl': round(v['pnl'], 2), 'trades': v['trades']}
                           for k, v in by_strategy.items()},
            'best_hour': max(by_hour.items(), key=lambda x: x[1])[0],
            'worst_hour': min(by_hour.items(), key=lambda x: x[1])[0],
            'best_day': ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'][max(by_day.items(), key=lambda x: x[1])[0]],
            'worst_day': ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'][min(by_day.items(), key=lambda x: x[1])[0]]
        }
    
    def get_performance_heatmap(self) -> dict:
        """
        Get performance by hour and day (heatmap data).
        """
        # 24 hours x 7 days
        heatmap = [[0 for _ in range(24)] for _ in range(7)]
        counts = [[0 for _ in range(24)] for _ in range(7)]
        
        for trade in self.trades:
            try:
                dt = datetime.fromisoformat(trade['timestamp'])
                day = dt.weekday()
                hour = dt.hour
                pnl = trade.get('pnl', 0)
                
                heatmap[day][hour] += pnl
                counts[day][hour] += 1
            except:
                pass
        
        # Calculate averages
        avg_heatmap = []
        for day in range(7):
            day_data = []
            for hour in range(24):
                if counts[day][hour] > 0:
                    avg = heatmap[day][hour] / counts[day][hour]
                else:
                    avg = 0
                day_data.append(round(avg, 2))
            avg_heatmap.append(day_data)
        
        return {
            'days': ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'],
            'hours': list(range(24)),
            'data': avg_heatmap,
            'note': 'Values are average P&L per trade'
        }
    
    def get_drawdown_analysis(self) -> dict:
        """
        Analyze drawdown periods.
        """
        if not self.trades:
            return {'max_drawdown': 0}
        
        # Sort by time
        sorted_trades = sorted(self.trades, key=lambda x: x.get('timestamp', ''))
        
        # Calculate cumulative P&L
        cumulative = []
        running_pnl = 0
        
        for trade in sorted_trades:
            running_pnl += trade.get('pnl', 0)
            cumulative.append(running_pnl)
        
        # Calculate drawdowns
        peak = 0
        max_drawdown = 0
        current_drawdown = 0
        
        for value in cumulative:
            if value > peak:
                peak = value
            
            drawdown = peak - value
            if drawdown > max_drawdown:
                max_drawdown = drawdown
        
        return {
            'max_drawdown': round(max_drawdown, 2),
            'current_drawdown': round(peak - cumulative[-1], 2) if cumulative else 0,
            'peak_pnl': round(peak, 2),
            'current_pnl': round(cumulative[-1], 2) if cumulative else 0
        }
    
    def get_win_streak_analysis(self) -> dict:
        """
        Analyze winning and losing streaks.
        """
        if not self.trades:
            return {}
        
        sorted_trades = sorted(self.trades, key=lambda x: x.get('timestamp', ''))
        
        max_win_streak = 0
        max_loss_streak = 0
        current_streak = 0
        last_win = None
        
        for trade in sorted_trades:
            is_win = trade.get('pnl', 0) > 0
            
            if last_win is None:
                current_streak = 1
            elif is_win == last_win:
                current_streak += 1
            else:
                if last_win:
                    max_win_streak = max(max_win_streak, current_streak)
                else:
                    max_loss_streak = max(max_loss_streak, current_streak)
                current_streak = 1
            
            last_win = is_win
        
        # Final streak
        if last_win:
            max_win_streak = max(max_win_streak, current_streak)
        else:
            max_loss_streak = max(max_loss_streak, current_streak)
        
        return {
            'max_win_streak': max_win_streak,
            'max_loss_streak': max_loss_streak,
            'current_streak': current_streak,
            'current_streak_type': 'WIN' if last_win else 'LOSS'
        }
    
    def get_risk_metrics(self) -> dict:
        """
        Calculate risk-adjusted metrics.
        """
        if len(self.trades) < 10:
            return {'note': 'Need at least 10 trades'}
        
        pnls = [t.get('pnl', 0) for t in self.trades]
        
        avg_pnl = np.mean(pnls)
        std_pnl = np.std(pnls)
        
        # Sharpe-like ratio
        sharpe = avg_pnl / std_pnl if std_pnl > 0 else 0
        
        # Profit factor
        gross_profit = sum(p for p in pnls if p > 0)
        gross_loss = abs(sum(p for p in pnls if p < 0))
        profit_factor = gross_profit / gross_loss if gross_loss > 0 else float('inf')
        
        # Win rate
        wins = sum(1 for p in pnls if p > 0)
        win_rate = wins / len(pnls) * 100
        
        # Average win/loss
        avg_win = np.mean([p for p in pnls if p > 0]) if wins > 0 else 0
        avg_loss = np.mean([p for p in pnls if p < 0]) if (len(pnls) - wins) > 0 else 0
        
        return {
            'sharpe_ratio': round(sharpe, 2),
            'profit_factor': round(profit_factor, 2),
            'win_rate': round(win_rate, 1),
            'avg_win': round(avg_win, 2),
            'avg_loss': round(avg_loss, 2),
            'risk_reward': round(abs(avg_win / avg_loss), 2) if avg_loss != 0 else 0,
            'expectancy': round(avg_pnl, 2)
        }
    
    def get_full_report(self) -> dict:
        """
        Get comprehensive analytics report.
        """
        return {
            'attribution': self.get_pnl_attribution(),
            'drawdown': self.get_drawdown_analysis(),
            'streaks': self.get_win_streak_analysis(),
            'risk_metrics': self.get_risk_metrics(),
            'patterns': self.get_pattern_analysis(),
            'regime_perf': self.get_regime_performance(),
            'generated_at': datetime.now().isoformat()
        }

    def get_pattern_analysis(self) -> Dict:
        """
        Fix 61: Trade Journal Auto-Learn.
        Analyzes trades to find high/low probability patterns based on time and regime.
        """
        if not self.trades:
            return {}
            
        df = pd.DataFrame(self.trades)
        if df.empty:
            return {}
            
        # Ensure regex extraction for hour/day if not present
        if 'timestamp' in df.columns:
            df['entry_dt'] = pd.to_datetime(df['timestamp'])
            df['hour'] = df['entry_dt'].dt.hour
            df['day'] = df['entry_dt'].dt.day_name()
        
        # 1. Analyze by Hour
        hourly = df.groupby('hour')['pnl'].agg(['count', 'mean', 'sum', lambda x: (x > 0).mean()])
        hourly.columns = ['trades', 'avg_pnl', 'total_pnl', 'win_rate']
        
        # 2. Analyze by Day
        daily = df.groupby('day')['pnl'].agg(['count', 'mean', 'sum', lambda x: (x > 0).mean()])
        daily.columns = ['trades', 'avg_pnl', 'total_pnl', 'win_rate']
        
        # 3. Analyze by Regime (if available)
        regime_stats = {}
        if '_regime_at_entry' in df.columns:
            regime = df.groupby('_regime_at_entry')['pnl'].agg(['count', 'mean', 'sum', lambda x: (x > 0).mean()])
            regime.columns = ['trades', 'avg_pnl', 'total_pnl', 'win_rate']
            regime_stats = regime.to_dict('index')

        # Identify Patterns
        patterns = {
            'best_hours': hourly[hourly['win_rate'] > 0.6].index.tolist(),
            'worst_hours': hourly[hourly['win_rate'] < 0.4].index.tolist(),
            'best_days': daily[daily['win_rate'] > 0.6].index.tolist(),
            'worst_days': daily[daily['win_rate'] < 0.4].index.tolist(),
            'regime_stats': regime_stats
        }
        
        return patterns

    def get_regime_performance(self) -> Dict:
        """
        Fix 60: Regime-Specific Performance.
        Used by Self-Optimizer to adjust weights per regime.
        """
        if not self.trades:
            return {}
            
        df = pd.DataFrame(self.trades)
        if '_regime_at_entry' not in df.columns:
            return {}
            
        # Group by strategy AND regime if possible, currently we just do regime
        regime_perf = df.groupby('_regime_at_entry')['pnl'].sum().to_dict()
        return regime_perf
