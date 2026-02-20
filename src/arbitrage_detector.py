"""
Multi-Exchange Arbitrage Detector
Detects price discrepancies between exchanges for arbitrage opportunities.
"""
import ccxt
from datetime import datetime


class ArbitrageDetector:
    """
    Monitors price differences across exchanges for arbitrage opportunities.
    """
    
    def __init__(self, exchanges: list = None):
        """
        Initialize with list of exchange IDs.
        Default: Binance, KuCoin, Bybit
        """
        exchange_ids = exchanges or ['binance', 'kucoin', 'bybit']
        
        self.exchanges = {}
        for ex_id in exchange_ids:
            try:
                self.exchanges[ex_id] = getattr(ccxt, ex_id)({
                    'enableRateLimit': True,
                    'timeout': 10000
                })
            except Exception as e:
                print(f"[ARBITRAGE] Could not init {ex_id}: {e}")
        
        self.min_spread_pct = 0.5  # Minimum spread to consider (0.5%)
        self.cache = {}
    
    def get_prices(self, symbol: str) -> dict:
        """
        Get current price for symbol across all exchanges.
        """
        prices = {}
        
        for ex_id, exchange in self.exchanges.items():
            try:
                ticker = exchange.fetch_ticker(symbol)
                prices[ex_id] = {
                    'bid': ticker.get('bid', 0),
                    'ask': ticker.get('ask', 0),
                    'last': ticker.get('last', 0),
                    'volume': ticker.get('quoteVolume', 0)
                }
            except Exception as e:
                # Symbol might not exist on this exchange
                pass
        
        return prices
    
    def find_arbitrage(self, symbol: str) -> dict:
        """
        Find arbitrage opportunity for a symbol.
        
        Returns:
            dict: {
                'opportunity': bool,
                'spread_pct': float,
                'buy_exchange': str,
                'sell_exchange': str,
                'buy_price': float,
                'sell_price': float,
                'potential_profit_pct': float
            }
        """
        prices = self.get_prices(symbol)
        
        if len(prices) < 2:
            return {'opportunity': False, 'reason': 'Not enough exchanges'}
        
        # Find best buy (lowest ask) and best sell (highest bid)
        best_buy = {'exchange': None, 'price': float('inf')}
        best_sell = {'exchange': None, 'price': 0}
        
        for ex_id, data in prices.items():
            if data['ask'] > 0 and data['ask'] < best_buy['price']:
                best_buy = {'exchange': ex_id, 'price': data['ask']}
            if data['bid'] > best_sell['price']:
                best_sell = {'exchange': ex_id, 'price': data['bid']}
        
        if not best_buy['exchange'] or not best_sell['exchange']:
            return {'opportunity': False, 'reason': 'Invalid prices'}
        
        if best_buy['exchange'] == best_sell['exchange']:
            return {'opportunity': False, 'reason': 'Same exchange'}
        
        # Calculate spread
        spread = best_sell['price'] - best_buy['price']
        spread_pct = (spread / best_buy['price']) * 100
        
        # Account for fees (assume 0.1% per trade, both sides)
        fee_pct = 0.2
        net_profit_pct = spread_pct - fee_pct
        
        opportunity = net_profit_pct > self.min_spread_pct
        
        return {
            'opportunity': opportunity,
            'symbol': symbol,
            'spread_pct': round(spread_pct, 3),
            'net_profit_pct': round(net_profit_pct, 3),
            'buy_exchange': best_buy['exchange'],
            'buy_price': best_buy['price'],
            'sell_exchange': best_sell['exchange'],
            'sell_price': best_sell['price'],
            'timestamp': datetime.now().isoformat()
        }
    
    def scan_opportunities(self, symbols: list) -> list:
        """
        Scan multiple symbols for arbitrage opportunities.
        """
        opportunities = []
        
        for symbol in symbols:
            result = self.find_arbitrage(symbol)
            if result.get('opportunity'):
                opportunities.append(result)
        
        # Sort by profit potential
        opportunities.sort(key=lambda x: x.get('net_profit_pct', 0), reverse=True)
        
        return opportunities
    
    def find_triangular_arbitrage(self, base: str = 'USDT') -> list:
        """
        Find triangular arbitrage opportunities within a single exchange.
        Example: USDT -> BTC -> ETH -> USDT
        
        Note: This is computationally intensive and rarely profitable after fees.
        """
        opportunities = []
        
        # This would require loading all markets and calculating paths
        # For simplicity, we'll just check a few common triangles
        triangles = [
            ('BTC/USDT', 'ETH/BTC', 'ETH/USDT'),
            ('BTC/USDT', 'SOL/BTC', 'SOL/USDT'),
            ('BTC/USDT', 'BNB/BTC', 'BNB/USDT'),
        ]
        
        for ex_id, exchange in self.exchanges.items():
            for pair1, pair2, pair3 in triangles:
                try:
                    # Get prices
                    t1 = exchange.fetch_ticker(pair1)
                    t2 = exchange.fetch_ticker(pair2)
                    t3 = exchange.fetch_ticker(pair3)
                    
                    # Calculate forward path: USDT -> BTC -> ETH -> USDT
                    # Start with 1000 USDT
                    start = 1000
                    
                    # Buy BTC
                    btc = start / t1['ask']
                    # Buy ETH with BTC
                    eth = btc / t2['ask']
                    # Sell ETH for USDT
                    end = eth * t3['bid']
                    
                    profit_pct = ((end - start) / start) * 100
                    
                    # Account for 3 trades (0.1% each)
                    net_profit = profit_pct - 0.3
                    
                    if net_profit > 0.1:
                        opportunities.append({
                            'type': 'triangular',
                            'exchange': ex_id,
                            'path': f"{pair1} -> {pair2} -> {pair3}",
                            'profit_pct': round(net_profit, 3)
                        })
                        
                except Exception:
                    pass
        
        return opportunities
    
    def get_price_alert(self, symbol: str, threshold_pct: float = 0.3) -> dict:
        """
        Check if price differs significantly between exchanges.
        Useful as a signal filter (divergence = uncertainty).
        """
        prices = self.get_prices(symbol)
        
        if len(prices) < 2:
            return {'divergent': False, 'max_diff_pct': 0}
        
        all_prices = [p['last'] for p in prices.values() if p['last'] > 0]
        
        if not all_prices:
            return {'divergent': False, 'max_diff_pct': 0}
        
        min_price = min(all_prices)
        max_price = max(all_prices)
        
        diff_pct = ((max_price - min_price) / min_price) * 100
        
        return {
            'divergent': diff_pct > threshold_pct,
            'max_diff_pct': round(diff_pct, 3),
            'price_range': f"${min_price:.4f} - ${max_price:.4f}"
        }
