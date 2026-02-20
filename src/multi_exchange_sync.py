"""
Multi-Exchange Sync
Unified view and mirrored positions across exchanges.
"""
import ccxt
from datetime import datetime
from typing import Dict, List


class MultiExchangeSync:
    """
    Synchronize trading across multiple exchanges.
    Features:
    - Unified portfolio view
    - Mirror positions
    - Best price execution
    """
    
    def __init__(self):
        self.exchanges: Dict[str, object] = {}
        self.primary_exchange = None
    
    def add_exchange(self, name: str, exchange_id: str, 
                     api_key: str, secret: str, 
                     is_primary: bool = False) -> dict:
        """
        Add an exchange to sync.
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
            
            self.exchanges[name] = {
                'name': name,
                'exchange_id': exchange_id,
                'exchange': exchange,
                'is_primary': is_primary
            }
            
            if is_primary:
                self.primary_exchange = name
            
            return {'success': True, 'name': name}
            
        except Exception as e:
            return {'error': str(e)}
    
    def remove_exchange(self, name: str):
        """
        Remove an exchange.
        """
        if name in self.exchanges:
            del self.exchanges[name]
    
    def get_unified_balance(self) -> dict:
        """
        Get combined balance across all exchanges.
        """
        unified = {}
        by_exchange = {}
        
        for name, data in self.exchanges.items():
            try:
                balance = data['exchange'].fetch_balance()
                by_exchange[name] = {}
                
                for asset, values in balance.items():
                    if isinstance(values, dict) and values.get('total', 0) > 0:
                        amount = values['total']
                        
                        if asset not in unified:
                            unified[asset] = 0
                        unified[asset] += amount
                        
                        by_exchange[name][asset] = amount
                        
            except Exception as e:
                by_exchange[name] = {'error': str(e)}
        
        return {
            'unified': {k: round(v, 8) for k, v in unified.items() if v > 0},
            'by_exchange': by_exchange
        }
    
    def get_best_price(self, symbol: str, side: str) -> dict:
        """
        Find best price across exchanges.
        """
        best = None
        best_exchange = None
        
        for name, data in self.exchanges.items():
            try:
                ticker = data['exchange'].fetch_ticker(symbol)
                
                if side == 'BUY':
                    price = ticker['ask'] or ticker['last']
                    if best is None or price < best:
                        best = price
                        best_exchange = name
                else:
                    price = ticker['bid'] or ticker['last']
                    if best is None or price > best:
                        best = price
                        best_exchange = name
                        
            except:
                continue
        
        return {
            'symbol': symbol,
            'side': side,
            'best_price': best,
            'best_exchange': best_exchange,
            'savings_potential': 'Execute on ' + best_exchange if best_exchange else 'N/A'
        }
    
    def execute_best_price(self, symbol: str, side: str, amount: float) -> dict:
        """
        Execute order on exchange with best price.
        """
        best = self.get_best_price(symbol, side)
        
        if not best['best_exchange']:
            return {'error': 'No exchange has this pair'}
        
        exchange = self.exchanges[best['best_exchange']]['exchange']
        
        try:
            order = exchange.create_market_order(symbol, side.lower(), amount)
            
            return {
                'success': True,
                'exchange': best['best_exchange'],
                'order': order
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def mirror_position(self, from_exchange: str, to_exchange: str,
                        symbol: str, side: str, amount: float) -> dict:
        """
        Mirror a position from one exchange to another.
        """
        if from_exchange not in self.exchanges or to_exchange not in self.exchanges:
            return {'error': 'Exchange not found'}
        
        results = []
        
        # Execute on target exchange
        try:
            target = self.exchanges[to_exchange]['exchange']
            order = target.create_market_order(symbol, side.lower(), amount)
            results.append({
                'exchange': to_exchange,
                'status': 'SUCCESS',
                'order': order
            })
        except Exception as e:
            results.append({
                'exchange': to_exchange,
                'status': 'FAILED',
                'error': str(e)
            })
        
        return {'results': results}
    
    def sync_all_positions(self) -> dict:
        """
        Sync positions from primary to all other exchanges.
        """
        if not self.primary_exchange:
            return {'error': 'No primary exchange set'}
        
        primary = self.exchanges[self.primary_exchange]['exchange']
        
        try:
            # Get primary positions
            balance = primary.fetch_balance()
            positions = {
                k: v['total'] for k, v in balance.items()
                if isinstance(v, dict) and v.get('total', 0) > 0 and k not in ['USDT', 'USD', 'BUSD']
            }
            
            sync_results = []
            
            for name, data in self.exchanges.items():
                if name == self.primary_exchange:
                    continue
                
                # Compare and sync
                target_balance = data['exchange'].fetch_balance()
                
                for asset, amount in positions.items():
                    target_amount = target_balance.get(asset, {}).get('total', 0) or 0
                    diff = amount - target_amount
                    
                    if abs(diff) > amount * 0.05:  # >5% difference
                        sync_results.append({
                            'exchange': name,
                            'asset': asset,
                            'primary': amount,
                            'target': target_amount,
                            'diff': round(diff, 8),
                            'action_needed': 'BUY' if diff > 0 else 'SELL'
                        })
            
            return {
                'primary': self.primary_exchange,
                'sync_needed': sync_results
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def get_arbitrage_opportunities(self, symbols: List[str]) -> List[dict]:
        """
        Find arbitrage opportunities across exchanges.
        """
        opportunities = []
        
        for symbol in symbols:
            prices = {}
            
            for name, data in self.exchanges.items():
                try:
                    ticker = data['exchange'].fetch_ticker(symbol)
                    prices[name] = {
                        'bid': ticker['bid'],
                        'ask': ticker['ask']
                    }
                except:
                    continue
            
            if len(prices) < 2:
                continue
            
            # Find best bid and ask
            best_bid = max(prices.items(), key=lambda x: x[1]['bid'] or 0)
            best_ask = min(prices.items(), key=lambda x: x[1]['ask'] or float('inf'))
            
            if best_bid[1]['bid'] and best_ask[1]['ask']:
                spread = (best_bid[1]['bid'] - best_ask[1]['ask']) / best_ask[1]['ask']
                
                if spread > 0.001:  # >0.1% spread
                    opportunities.append({
                        'symbol': symbol,
                        'buy_exchange': best_ask[0],
                        'buy_price': best_ask[1]['ask'],
                        'sell_exchange': best_bid[0],
                        'sell_price': best_bid[1]['bid'],
                        'spread_pct': round(spread * 100, 3)
                    })
        
        return sorted(opportunities, key=lambda x: x['spread_pct'], reverse=True)
    
    def get_exchange_status(self) -> List[dict]:
        """
        Get status of all connected exchanges.
        """
        status = []
        
        for name, data in self.exchanges.items():
            try:
                data['exchange'].fetch_balance()
                status.append({
                    'name': name,
                    'exchange_id': data['exchange_id'],
                    'status': 'CONNECTED',
                    'is_primary': data['is_primary']
                })
            except Exception as e:
                status.append({
                    'name': name,
                    'status': 'ERROR',
                    'error': str(e)
                })
        
        return status
