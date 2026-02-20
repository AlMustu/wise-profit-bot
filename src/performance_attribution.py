"""
Performance Attribution
Identifies which strategies and indicators contribute most to profits.
"""
import numpy as np
from collections import defaultdict
from datetime import datetime, timedelta
from src.database_manager import DatabaseManager


class PerformanceAttributor:
    """
    Attributes performance to specific strategies, indicators, and conditions.
    Features:
    - P&L by signal type
    - Indicator contribution analysis
    - Time of day analysis
    - Market condition attribution
    """
    
    def __init__(self, db: DatabaseManager = None):
        self.db = db or DatabaseManager()
    
    def get_trades(self, days: int = 30) -> list:
        """
        Get closed trades for analysis.
        """
        trades = self.db.get_all_trades()
        cutoff = datetime.now() - timedelta(days=days)
        
        closed = [
            t for t in trades 
            if t['status'] == 'CLOSED' and 
            t.get('exit_time') and
            datetime.fromisoformat(t['exit_time']) > cutoff
        ]
        
        return closed
    
    def attribute_by_signal(self, days: int = 30) -> dict:
        """
        Attribute P&L to different signal types.
        """
        trades = self.get_trades(days)
        
        signals = defaultdict(lambda: {'trades': 0, 'wins': 0, 'pnl': 0})
        
        for trade in trades:
            reason = trade.get('reason', 'Unknown')
            
            # Extract signal type from reason
            if 'BOS' in reason.upper():
                signal = 'Break of Structure'
            elif 'FVG' in reason.upper():
                signal = 'Fair Value Gap'
            elif 'EMA' in reason.upper():
                signal = 'EMA Crossover'
            elif 'RSI' in reason.upper():
                signal = 'RSI Signal'
            elif 'SUPPORT' in reason.upper() or 'RESISTANCE' in reason.upper():
                signal = 'Support/Resistance'
            elif 'MACD' in reason.upper():
                signal = 'MACD Signal'
            elif 'VOLUME' in reason.upper():
                signal = 'Volume Signal'
            else:
                signal = 'Other'
            
            pnl = trade.get('pnl', 0)
            signals[signal]['trades'] += 1
            signals[signal]['pnl'] += pnl
            if pnl > 0:
                signals[signal]['wins'] += 1
        
        # Calculate metrics
        result = {}
        total_pnl = sum(s['pnl'] for s in signals.values())
        
        for signal, data in signals.items():
            win_rate = data['wins'] / data['trades'] * 100 if data['trades'] > 0 else 0
            contribution = data['pnl'] / total_pnl * 100 if total_pnl != 0 else 0
            
            result[signal] = {
                'trades': data['trades'],
                'wins': data['wins'],
                'win_rate': round(win_rate, 1),
                'total_pnl': round(data['pnl'], 2),
                'contribution_pct': round(contribution, 1)
            }
        
        # Sort by contribution
        result = dict(sorted(result.items(), key=lambda x: x[1]['total_pnl'], reverse=True))
        
        return result
    
    def attribute_by_indicator(self, days: int = 30) -> dict:
        """
        Attribute performance to specific indicators mentioned in trades.
        """
        trades = self.get_trades(days)
        
        indicators = ['RSI', 'EMA', 'MACD', 'BB', 'ADX', 'VWAP', 'ATR', 'Volume']
        indicator_stats = {ind: {'trades': 0, 'pnl': 0, 'wins': 0} for ind in indicators}
        
        for trade in trades:
            reason = trade.get('reason', '').upper()
            pnl = trade.get('pnl', 0)
            
            for ind in indicators:
                if ind in reason:
                    indicator_stats[ind]['trades'] += 1
                    indicator_stats[ind]['pnl'] += pnl
                    if pnl > 0:
                        indicator_stats[ind]['wins'] += 1
        
        result = {}
        for ind, data in indicator_stats.items():
            if data['trades'] > 0:
                result[ind] = {
                    'trades': data['trades'],
                    'total_pnl': round(data['pnl'], 2),
                    'win_rate': round(data['wins'] / data['trades'] * 100, 1),
                    'avg_pnl': round(data['pnl'] / data['trades'], 2)
                }
        
        return dict(sorted(result.items(), key=lambda x: x[1]['total_pnl'], reverse=True))
    
    def attribute_by_time(self, days: int = 30) -> dict:
        """
        Attribute performance to time of day.
        """
        trades = self.get_trades(days)
        
        hourly = {h: {'trades': 0, 'pnl': 0, 'wins': 0} for h in range(24)}
        
        for trade in trades:
            entry_time = trade.get('entry_time', '')
            if entry_time:
                try:
                    hour = datetime.fromisoformat(entry_time).hour
                    pnl = trade.get('pnl', 0)
                    
                    hourly[hour]['trades'] += 1
                    hourly[hour]['pnl'] += pnl
                    if pnl > 0:
                        hourly[hour]['wins'] += 1
                except:
                    continue
        
        result = {}
        for hour, data in hourly.items():
            if data['trades'] > 0:
                result[f"{hour:02d}:00"] = {
                    'trades': data['trades'],
                    'total_pnl': round(data['pnl'], 2),
                    'win_rate': round(data['wins'] / data['trades'] * 100, 1)
                }
        
        return result
    
    def attribute_by_market_condition(self, days: int = 30) -> dict:
        """
        Attribute performance to market conditions.
        """
        trades = self.get_trades(days)
        
        conditions = defaultdict(lambda: {'trades': 0, 'pnl': 0, 'wins': 0})
        
        for trade in trades:
            reason = trade.get('reason', '').upper()
            pnl = trade.get('pnl', 0)
            
            # Extract market condition
            if 'TRENDING' in reason or 'TREND' in reason:
                cond = 'Trending'
            elif 'RANGING' in reason or 'RANGE' in reason:
                cond = 'Ranging'
            elif 'VOLATILE' in reason or 'VOLATILITY' in reason:
                cond = 'High Volatility'
            else:
                cond = 'Unknown'
            
            conditions[cond]['trades'] += 1
            conditions[cond]['pnl'] += pnl
            if pnl > 0:
                conditions[cond]['wins'] += 1
        
        result = {}
        for cond, data in conditions.items():
            if data['trades'] > 0:
                result[cond] = {
                    'trades': data['trades'],
                    'total_pnl': round(data['pnl'], 2),
                    'win_rate': round(data['wins'] / data['trades'] * 100, 1)
                }
        
        return result
    
    def get_best_performers(self, days: int = 30) -> dict:
        """
        Get top performing elements.
        """
        signals = self.attribute_by_signal(days)
        indicators = self.attribute_by_indicator(days)
        times = self.attribute_by_time(days)
        
        # Find best in each category
        best_signal = max(signals.items(), key=lambda x: x[1]['total_pnl'])[0] if signals else None
        best_indicator = max(indicators.items(), key=lambda x: x[1]['total_pnl'])[0] if indicators else None
        
        # Best trading hours
        sorted_times = sorted(times.items(), key=lambda x: x[1]['total_pnl'], reverse=True)
        best_hours = [t[0] for t in sorted_times[:3]] if sorted_times else []
        
        return {
            'best_signal': best_signal,
            'best_indicator': best_indicator,
            'best_trading_hours': best_hours,
            'details': {
                'signals': signals,
                'indicators': indicators
            }
        }
    
    def get_worst_performers(self, days: int = 30) -> dict:
        """
        Get worst performing elements to eliminate.
        """
        signals = self.attribute_by_signal(days)
        indicators = self.attribute_by_indicator(days)
        
        # Find worst
        losing_signals = {k: v for k, v in signals.items() if v['total_pnl'] < 0}
        losing_indicators = {k: v for k, v in indicators.items() if v['total_pnl'] < 0}
        
        return {
            'signals_to_avoid': list(losing_signals.keys()),
            'indicators_to_avoid': list(losing_indicators.keys()),
            'details': {
                'losing_signals': losing_signals,
                'losing_indicators': losing_indicators
            }
        }
    
    def get_full_attribution_report(self, days: int = 30) -> dict:
        """
        Get complete attribution report.
        """
        return {
            'period_days': days,
            'by_signal': self.attribute_by_signal(days),
            'by_indicator': self.attribute_by_indicator(days),
            'by_time': self.attribute_by_time(days),
            'by_market_condition': self.attribute_by_market_condition(days),
            'best_performers': self.get_best_performers(days),
            'worst_performers': self.get_worst_performers(days)
        }
