"""
Auto-Rebalancing Portfolio Manager
Automatically rebalances portfolio to target allocations.
"""
from datetime import datetime
from src.exchange_manager import ExchangeManager
from src.database_manager import DatabaseManager


class PortfolioRebalancer:
    """
    Manages portfolio allocations and triggers rebalancing.
    """
    
    def __init__(self, exchange: ExchangeManager):
        self.exchange = exchange
        
        # Default target allocations (can be customized)
        self.target_allocations = {
            'BTC': 0.40,   # 40%
            'ETH': 0.30,   # 30%
            'USDT': 0.30   # 30% cash
        }
        
        self.rebalance_threshold = 0.05  # Rebalance if 5% off target
        self.min_trade_usd = 10  # Minimum trade size
    
    def set_allocations(self, allocations: dict):
        """
        Set target allocations.
        
        Args:
            allocations: Dict of asset -> percentage (should sum to 1.0)
        """
        total = sum(allocations.values())
        if abs(total - 1.0) > 0.01:
            raise ValueError(f"Allocations must sum to 1.0, got {total}")
        
        self.target_allocations = allocations
    
    def get_current_portfolio(self) -> dict:
        """
        Get current portfolio with USD values.
        """
        try:
            balance = self.exchange.fetch_balance()
            if not balance:
                return {'error': 'Could not fetch balance'}
            
            portfolio = {}
            total_usd = 0
            
            # Get prices for non-USDT assets
            for asset in self.target_allocations.keys():
                if asset == 'USDT':
                    amount = balance.get('USDT', {}).get('total', 0) or 0
                    portfolio[asset] = {'amount': amount, 'usd_value': amount, 'price': 1}
                    total_usd += amount
                else:
                    amount = balance.get(asset, {}).get('total', 0) or 0
                    if amount > 0:
                        try:
                            ticker = self.exchange.exchange.fetch_ticker(f"{asset}/USDT")
                            price = ticker['last']
                            usd_value = amount * price
                            portfolio[asset] = {'amount': amount, 'usd_value': usd_value, 'price': price}
                            total_usd += usd_value
                        except:
                            portfolio[asset] = {'amount': amount, 'usd_value': 0, 'price': 0}
                    else:
                        portfolio[asset] = {'amount': 0, 'usd_value': 0, 'price': 0}
            
            # Calculate current allocations
            for asset in portfolio:
                portfolio[asset]['current_pct'] = portfolio[asset]['usd_value'] / total_usd if total_usd > 0 else 0
                portfolio[asset]['target_pct'] = self.target_allocations.get(asset, 0)
                portfolio[asset]['deviation'] = portfolio[asset]['current_pct'] - portfolio[asset]['target_pct']
            
            return {
                'total_usd': round(total_usd, 2),
                'assets': portfolio,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def calculate_rebalance_trades(self) -> list:
        """
        Calculate trades needed to rebalance.
        
        Returns:
            list: List of trades [{asset, action, amount, usd_value}]
        """
        portfolio = self.get_current_portfolio()
        
        if 'error' in portfolio:
            return []
        
        trades = []
        total_usd = portfolio['total_usd']
        
        for asset, data in portfolio['assets'].items():
            if asset == 'USDT':
                continue
            
            deviation = data['deviation']
            
            # Only rebalance if deviation exceeds threshold
            if abs(deviation) < self.rebalance_threshold:
                continue
            
            target_usd = total_usd * data['target_pct']
            current_usd = data['usd_value']
            diff_usd = target_usd - current_usd
            
            if abs(diff_usd) < self.min_trade_usd:
                continue
            
            if diff_usd > 0:
                # Need to buy
                trades.append({
                    'asset': asset,
                    'action': 'BUY',
                    'usd_value': round(diff_usd, 2),
                    'amount': round(diff_usd / data['price'], 6) if data['price'] > 0 else 0,
                    'reason': f"Underweight by {abs(deviation)*100:.1f}%"
                })
            else:
                # Need to sell
                trades.append({
                    'asset': asset,
                    'action': 'SELL',
                    'usd_value': round(abs(diff_usd), 2),
                    'amount': round(abs(diff_usd) / data['price'], 6) if data['price'] > 0 else 0,
                    'reason': f"Overweight by {abs(deviation)*100:.1f}%"
                })
        
        return trades
    
    def execute_rebalance(self, dry_run: bool = True) -> dict:
        """
        Execute rebalancing trades.
        
        Args:
            dry_run: If True, only simulate trades
        """
        trades = self.calculate_rebalance_trades()
        
        if not trades:
            return {'status': 'BALANCED', 'message': 'Portfolio within target allocations'}
        
        results = []
        
        # Execute sells first to free up capital
        for trade in sorted(trades, key=lambda x: x['action'] == 'BUY'):
            symbol = f"{trade['asset']}/USDT"
            
            if dry_run:
                results.append({
                    **trade,
                    'symbol': symbol,
                    'status': 'DRY_RUN'
                })
            else:
                try:
                    if trade['action'] == 'BUY':
                        order = self.exchange.place_order(symbol, 'buy', trade['amount'])
                    else:
                        order = self.exchange.place_order(symbol, 'sell', trade['amount'])
                    
                    results.append({
                        **trade,
                        'symbol': symbol,
                        'status': 'EXECUTED',
                        'order': order
                    })
                except Exception as e:
                    results.append({
                        **trade,
                        'symbol': symbol,
                        'status': 'FAILED',
                        'error': str(e)
                    })
        
        return {
            'status': 'REBALANCED' if not dry_run else 'SIMULATED',
            'trades': results
        }
    
    def should_rebalance(self) -> bool:
        """
        Check if rebalancing is needed.
        """
        portfolio = self.get_current_portfolio()
        
        if 'error' in portfolio:
            return False
        
        for asset, data in portfolio['assets'].items():
            if abs(data['deviation']) >= self.rebalance_threshold:
                return True
        
        return False
