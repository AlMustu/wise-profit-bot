"""
DCA Scheduler
Automated Dollar-Cost Averaging for portfolio building.
"""
import schedule
import threading
from datetime import datetime, timedelta
from typing import List


class DCAScheduler:
    """
    Automated DCA (Dollar-Cost Averaging) scheduler.
    Features:
    - Daily/weekly/monthly auto-buys
    - Smart timing (buy dips)
    - Multi-asset DCA
    """
    
    def __init__(self, exchange=None):
        self.exchange = exchange
        
        # DCA schedules
        self.schedules: List[dict] = []
        
        # Execution history
        self.history = []
        
        # Smart timing settings
        self.smart_timing = True
        self.dip_threshold = 0.03  # 3% dip = buy immediately
        
        # Thread for scheduler
        self.running = False
        self.thread = None
    
    def add_schedule(self, symbol: str, amount_usd: float, 
                     frequency: str = 'daily', time: str = '12:00') -> dict:
        """
        Add a DCA schedule.
        
        frequency: 'daily', 'weekly', 'monthly'
        time: HH:MM format
        """
        schedule_id = f"dca_{symbol.replace('/', '')}_{len(self.schedules)}"
        
        dca = {
            'id': schedule_id,
            'symbol': symbol,
            'amount_usd': amount_usd,
            'frequency': frequency,
            'time': time,
            'enabled': True,
            'total_invested': 0,
            'total_amount': 0,
            'avg_price': 0,
            'executions': 0,
            'created': datetime.now().isoformat()
        }
        
        self.schedules.append(dca)
        self._setup_schedule(dca)
        
        return dca
    
    def _setup_schedule(self, dca: dict):
        """
        Set up the schedule job.
        """
        if dca['frequency'] == 'daily':
            schedule.every().day.at(dca['time']).do(
                self._execute_dca, dca['id']
            )
        elif dca['frequency'] == 'weekly':
            schedule.every().monday.at(dca['time']).do(
                self._execute_dca, dca['id']
            )
        elif dca['frequency'] == 'monthly':
            # Check daily and execute on 1st of month
            schedule.every().day.at(dca['time']).do(
                self._check_monthly, dca['id']
            )
    
    def _check_monthly(self, schedule_id: str):
        """
        Check if it's the 1st of the month for monthly DCA.
        """
        if datetime.now().day == 1:
            self._execute_dca(schedule_id)
    
    def _execute_dca(self, schedule_id: str) -> dict:
        """
        Execute a DCA buy.
        """
        dca = next((d for d in self.schedules if d['id'] == schedule_id), None)
        if not dca or not dca['enabled']:
            return {'skipped': True}
        
        try:
            symbol = dca['symbol']
            amount_usd = dca['amount_usd']
            
            # Get price
            ticker = self.exchange.exchange.fetch_ticker(symbol)
            price = ticker['last']
            
            # Calculate amount to buy
            amount = amount_usd / price
            
            # Execute buy
            order = self.exchange.exchange.create_market_order(
                symbol, 'buy', amount
            )
            
            # Update stats
            dca['total_invested'] += amount_usd
            dca['total_amount'] += amount
            dca['avg_price'] = dca['total_invested'] / dca['total_amount']
            dca['executions'] += 1
            
            result = {
                'schedule_id': schedule_id,
                'symbol': symbol,
                'amount': amount,
                'price': price,
                'usd': amount_usd,
                'time': datetime.now().isoformat()
            }
            
            self.history.append(result)
            print(f"[DCA] Bought {amount:.6f} {symbol} at ${price}")
            
            return result
            
        except Exception as e:
            return {'error': str(e)}
    
    def execute_now(self, schedule_id: str) -> dict:
        """
        Execute DCA immediately (manual trigger).
        """
        return self._execute_dca(schedule_id)
    
    def check_dip_buy(self, symbol: str) -> dict:
        """
        Check if there's a dip opportunity for smart DCA.
        """
        if not self.smart_timing:
            return {'dip': False}
        
        try:
            # Get 24h price data
            df = self.exchange.fetch_ohlcv(symbol, '1h', 24)
            
            if df.empty:
                return {'dip': False}
            
            high_24h = df['high'].max()
            current = df['close'].iloc[-1]
            
            drop_pct = (high_24h - current) / high_24h
            
            if drop_pct >= self.dip_threshold:
                return {
                    'dip': True,
                    'drop_pct': round(drop_pct * 100, 2),
                    'current': current,
                    'high_24h': high_24h,
                    'recommendation': 'BUY_NOW'
                }
            
            return {'dip': False, 'drop_pct': round(drop_pct * 100, 2)}
            
        except Exception as e:
            return {'error': str(e)}
    
    def remove_schedule(self, schedule_id: str):
        """
        Remove a DCA schedule.
        """
        self.schedules = [d for d in self.schedules if d['id'] != schedule_id]
        schedule.clear(schedule_id)
    
    def pause_schedule(self, schedule_id: str, paused: bool = True):
        """
        Pause or resume a schedule.
        """
        for dca in self.schedules:
            if dca['id'] == schedule_id:
                dca['enabled'] = not paused
                break
    
    def get_portfolio_summary(self) -> dict:
        """
        Get summary of DCA portfolio.
        """
        total_invested = sum(d['total_invested'] for d in self.schedules)
        
        # Calculate current values
        portfolio = []
        total_value = 0
        
        for dca in self.schedules:
            try:
                ticker = self.exchange.exchange.fetch_ticker(dca['symbol'])
                current_value = dca['total_amount'] * ticker['last']
                pnl = current_value - dca['total_invested']
                
                portfolio.append({
                    'symbol': dca['symbol'],
                    'invested': round(dca['total_invested'], 2),
                    'value': round(current_value, 2),
                    'pnl': round(pnl, 2),
                    'amount': dca['total_amount'],
                    'avg_price': round(dca['avg_price'], 4)
                })
                
                total_value += current_value
            except:
                continue
        
        return {
            'total_invested': round(total_invested, 2),
            'current_value': round(total_value, 2),
            'total_pnl': round(total_value - total_invested, 2),
            'assets': portfolio
        }
    
    def start(self):
        """
        Start the DCA scheduler.
        """
        if self.running:
            return
        
        self.running = True
        
        def run():
            while self.running:
                schedule.run_pending()
                import time
                time.sleep(60)
        
        self.thread = threading.Thread(target=run, daemon=True)
        self.thread.start()
        print("[DCA] Scheduler started")
    
    def stop(self):
        """
        Stop the DCA scheduler.
        """
        self.running = False
    
    def get_all_schedules(self) -> List[dict]:
        """
        Get all DCA schedules.
        """
        return [{
            'id': d['id'],
            'symbol': d['symbol'],
            'amount': d['amount_usd'],
            'frequency': d['frequency'],
            'time': d['time'],
            'enabled': d['enabled'],
            'executions': d['executions'],
            'total_invested': round(d['total_invested'], 2)
        } for d in self.schedules]
