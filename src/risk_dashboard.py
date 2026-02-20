"""
Risk Dashboard
Real-time risk monitoring, exposure tracking, and auto risk reduction.
"""
from datetime import datetime
from src.database_manager import DatabaseManager
from src.exchange_manager import ExchangeManager


class RiskDashboard:
    """
    Monitors portfolio risk and provides alerts for risk management.
    """
    
    def __init__(self, exchange: ExchangeManager, db: DatabaseManager):
        self.exchange = exchange
        self.db = db
        
        # Risk limits
        self.max_total_exposure_pct = 0.50  # Max 50% of balance in trades
        self.max_single_asset_pct = 0.20    # Max 20% in one asset
        self.max_drawdown_pct = 0.15        # Stop trading after 15% drawdown
        self.max_daily_loss_pct = 0.05      # Stop trading after 5% daily loss
        self.max_correlation = 0.8          # Avoid highly correlated positions
        
        # Tracking
        self.starting_balance = None
        self.peak_balance = None
    
    def get_portfolio_exposure(self) -> dict:
        """
        Calculate current portfolio exposure.
        """
        try:
            balance = self.exchange.fetch_balance()
            if not balance:
                return {'error': 'Could not fetch balance'}
            
            # Get USDT balance
            usdt_free = balance.get('USDT', {}).get('free', 0) or 0
            usdt_total = balance.get('USDT', {}).get('total', 0) or 0
            
            # Calculate exposure from open trades
            open_trades = [t for t in self.db.get_all_trades() if t['status'] == 'OPEN']
            
            total_exposure = 0
            exposures = {}
            
            for trade in open_trades:
                size = trade['entry_price'] * trade['amount']
                total_exposure += size
                
                symbol = trade['symbol']
                base = symbol.split('/')[0]
                exposures[base] = exposures.get(base, 0) + size
            
            # Total portfolio value
            total_value = usdt_total + total_exposure
            
            # Calculate percentages
            exposure_pct = (total_exposure / total_value * 100) if total_value > 0 else 0
            
            asset_exposures = {}
            for asset, value in exposures.items():
                asset_exposures[asset] = {
                    'value_usd': round(value, 2),
                    'pct_of_portfolio': round(value / total_value * 100, 2) if total_value > 0 else 0
                }
            
            return {
                'total_value_usd': round(total_value, 2),
                'cash_usd': round(usdt_total, 2),
                'exposure_usd': round(total_exposure, 2),
                'exposure_pct': round(exposure_pct, 2),
                'open_positions': len(open_trades),
                'asset_breakdown': asset_exposures
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def get_drawdown(self) -> dict:
        """
        Calculate current drawdown from peak equity.
        """
        exposure = self.get_portfolio_exposure()
        
        if 'error' in exposure:
            return {'drawdown_pct': 0, 'from_peak': 0}
        
        current_value = exposure['total_value_usd']
        
        # Initialize peak if not set
        if self.peak_balance is None:
            self.peak_balance = current_value
        
        # Update peak
        if current_value > self.peak_balance:
            self.peak_balance = current_value
        
        # Calculate drawdown
        drawdown = self.peak_balance - current_value
        drawdown_pct = (drawdown / self.peak_balance * 100) if self.peak_balance > 0 else 0
        
        return {
            'current_value': round(current_value, 2),
            'peak_value': round(self.peak_balance, 2),
            'drawdown_usd': round(drawdown, 2),
            'drawdown_pct': round(drawdown_pct, 2)
        }
    
    def get_daily_pnl(self) -> dict:
        """
        Calculate today's PnL.
        """
        today = datetime.now().date()
        
        trades = self.db.get_all_trades()
        
        # Filter today's closed trades
        todays_trades = [
            t for t in trades 
            if t['status'] == 'CLOSED' and 
               t.get('exit_time') and 
               datetime.fromisoformat(t['exit_time']).date() == today
        ]
        
        pnl = sum(t.get('pnl', 0) for t in todays_trades)
        
        return {
            'date': str(today),
            'trades_closed': len(todays_trades),
            'pnl_usd': round(pnl, 2)
        }
    
    def check_risk_limits(self) -> dict:
        """
        Check all risk limits and return warnings/actions.
        """
        warnings = []
        should_stop_trading = False
        should_reduce_position = False
        
        # 1. Check exposure
        exposure = self.get_portfolio_exposure()
        if 'error' not in exposure:
            if exposure['exposure_pct'] > self.max_total_exposure_pct * 100:
                warnings.append(f"EXPOSURE HIGH: {exposure['exposure_pct']:.1f}% (max {self.max_total_exposure_pct*100}%)")
                should_reduce_position = True
            
            # Check single asset concentration
            for asset, data in exposure.get('asset_breakdown', {}).items():
                if data['pct_of_portfolio'] > self.max_single_asset_pct * 100:
                    warnings.append(f"CONCENTRATION: {asset} at {data['pct_of_portfolio']:.1f}%")
                    should_reduce_position = True
        
        # 2. Check drawdown
        drawdown = self.get_drawdown()
        if drawdown['drawdown_pct'] > self.max_drawdown_pct * 100:
            warnings.append(f"DRAWDOWN LIMIT: {drawdown['drawdown_pct']:.1f}% (max {self.max_drawdown_pct*100}%)")
            should_stop_trading = True
        
        # 3. Check daily loss
        daily = self.get_daily_pnl()
        if 'error' not in exposure:
            daily_loss_pct = abs(daily['pnl_usd']) / exposure['total_value_usd'] * 100 if daily['pnl_usd'] < 0 else 0
            if daily_loss_pct > self.max_daily_loss_pct * 100:
                warnings.append(f"DAILY LOSS LIMIT: {daily_loss_pct:.1f}% (max {self.max_daily_loss_pct*100}%)")
                should_stop_trading = True
        
        return {
            'status': 'DANGER' if should_stop_trading else 'WARNING' if warnings else 'OK',
            'warnings': warnings,
            'should_stop_trading': should_stop_trading,
            'should_reduce_position': should_reduce_position,
            'exposure': exposure,
            'drawdown': drawdown,
            'daily_pnl': daily
        }
    
    def get_risk_score(self) -> dict:
        """
        Calculate overall risk score (0-100, higher = riskier).
        """
        score = 0
        factors = []
        
        # Exposure factor (0-30 points)
        exposure = self.get_portfolio_exposure()
        if 'error' not in exposure:
            exp_score = min(exposure['exposure_pct'] / self.max_total_exposure_pct, 1) * 30
            score += exp_score
            factors.append(f"Exposure: {exp_score:.0f}/30")
        
        # Drawdown factor (0-30 points)
        drawdown = self.get_drawdown()
        dd_score = min(drawdown['drawdown_pct'] / (self.max_drawdown_pct * 100), 1) * 30
        score += dd_score
        factors.append(f"Drawdown: {dd_score:.0f}/30")
        
        # Concentration factor (0-20 points)
        if 'error' not in exposure:
            max_concentration = 0
            for asset, data in exposure.get('asset_breakdown', {}).items():
                if data['pct_of_portfolio'] > max_concentration:
                    max_concentration = data['pct_of_portfolio']
            conc_score = min(max_concentration / (self.max_single_asset_pct * 100), 1) * 20
            score += conc_score
            factors.append(f"Concentration: {conc_score:.0f}/20")
        
        # Open positions factor (0-20 points)
        if 'error' not in exposure:
            pos_score = min(exposure['open_positions'] / 10, 1) * 20
            score += pos_score
            factors.append(f"Positions: {pos_score:.0f}/20")
        
        # Determine risk level
        if score >= 70:
            level = 'CRITICAL'
        elif score >= 50:
            level = 'HIGH'
        elif score >= 30:
            level = 'MEDIUM'
        else:
            level = 'LOW'
        
        return {
            'score': round(score, 1),
            'level': level,
            'factors': factors
        }
    
    def get_full_dashboard(self) -> dict:
        """
        Get complete risk dashboard data.
        """
        return {
            'timestamp': datetime.now().isoformat(),
            'exposure': self.get_portfolio_exposure(),
            'drawdown': self.get_drawdown(),
            'daily_pnl': self.get_daily_pnl(),
            'risk_limits': self.check_risk_limits(),
            'risk_score': self.get_risk_score()
        }
