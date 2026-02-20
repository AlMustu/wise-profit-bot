"""
MEV Protection (Mempool Monitoring)
Protects against front-running and sandwich attacks.
"""
import requests
from datetime import datetime


class MEVProtector:
    """
    Protects against MEV (Maximal Extractable Value) attacks.
    Features:
    - Front-running detection
    - Sandwich attack detection
    - Safe transaction timing
    """
    
    def __init__(self):
        # MEV detection APIs
        self.flashbots_url = "https://blocks.flashbots.net"
        
        # Risk thresholds
        self.high_mev_gas_premium = 50  # Gwei above base = MEV bot activity
        self.sandwich_size_ratio = 0.1  # Trade > 10% of pool = sandwich risk
        
        # State
        self.recent_attacks = []
        self.is_high_risk_period = False
    
    def check_mempool_activity(self, network: str = 'ethereum') -> dict:
        """
        Check current mempool activity for MEV risks.
        """
        try:
            # Get pending transaction count
            if network == 'ethereum':
                url = "https://api.etherscan.io/api?module=proxy&action=eth_getBlockByNumber&tag=pending&boolean=true"
                response = requests.get(url, timeout=5)
                data = response.json()
                
                pending_txs = len(data.get('result', {}).get('transactions', []))
                
                return {
                    'network': network,
                    'pending_transactions': pending_txs,
                    'congested': pending_txs > 200,
                    'mev_risk': 'HIGH' if pending_txs > 300 else 'MODERATE' if pending_txs > 150 else 'LOW'
                }
            
            return {'network': network, 'mev_risk': 'UNKNOWN'}
            
        except Exception as e:
            return {'error': str(e), 'mev_risk': 'UNKNOWN'}
    
    def detect_sandwich_risk(self, symbol: str, trade_size_usd: float, 
                             pool_liquidity_usd: float) -> dict:
        """
        Detect if a trade is at risk of sandwich attack.
        
        Sandwich attacks target trades that:
        1. Are large relative to pool size
        2. Have high slippage tolerance
        3. Are on DEX with known MEV activity
        """
        if pool_liquidity_usd <= 0:
            return {'risk': 'UNKNOWN', 'reason': 'No liquidity data'}
        
        size_ratio = trade_size_usd / pool_liquidity_usd
        
        if size_ratio >= self.sandwich_size_ratio:
            return {
                'risk': 'HIGH',
                'reason': f"Trade is {size_ratio:.1%} of pool liquidity",
                'recommendation': 'Split into smaller orders',
                'suggested_splits': max(2, int(size_ratio / 0.05))
            }
        elif size_ratio >= 0.05:
            return {
                'risk': 'MODERATE',
                'reason': f"Trade is {size_ratio:.1%} of pool liquidity",
                'recommendation': 'Use private mempool or limit order'
            }
        else:
            return {
                'risk': 'LOW',
                'reason': f"Trade is only {size_ratio:.1%} of pool liquidity"
            }
    
    def detect_frontrun_risk(self, symbol: str, is_buy: bool, 
                             expected_price: float, current_price: float) -> dict:
        """
        Detect potential front-running by comparing expected vs actual price.
        """
        slippage = abs(current_price - expected_price) / expected_price
        
        # Unfavorable slippage in trade direction = potential front-run
        if is_buy and current_price > expected_price:
            if slippage > 0.01:  # > 1% slippage
                return {
                    'frontrun_detected': True,
                    'slippage_pct': round(slippage * 100, 2),
                    'recommendation': 'Cancel and retry with private mempool'
                }
        elif not is_buy and current_price < expected_price:
            if slippage > 0.01:
                return {
                    'frontrun_detected': True,
                    'slippage_pct': round(slippage * 100, 2),
                    'recommendation': 'Cancel and retry with private mempool'
                }
        
        return {'frontrun_detected': False, 'slippage_pct': round(slippage * 100, 2)}
    
    def get_safe_trade_params(self, trade_size_usd: float, 
                               pool_liquidity_usd: float) -> dict:
        """
        Get recommended parameters for safe trading.
        """
        sandwich_risk = self.detect_sandwich_risk('', trade_size_usd, pool_liquidity_usd)
        
        # Calculate safe slippage
        if sandwich_risk['risk'] == 'HIGH':
            max_slippage = 0.005  # 0.5%
            split_orders = True
            num_splits = sandwich_risk.get('suggested_splits', 3)
        elif sandwich_risk['risk'] == 'MODERATE':
            max_slippage = 0.01  # 1%
            split_orders = True
            num_splits = 2
        else:
            max_slippage = 0.02  # 2%
            split_orders = False
            num_splits = 1
        
        return {
            'max_slippage_pct': max_slippage * 100,
            'split_orders': split_orders,
            'num_splits': num_splits,
            'order_size_usd': trade_size_usd / num_splits,
            'use_private_mempool': sandwich_risk['risk'] == 'HIGH',
            'deadline_seconds': 120  # Short deadline to avoid delayed execution
        }
    
    def recommend_dex_route(self, trade_size_usd: float) -> dict:
        """
        Recommend safest DEX route for a trade.
        """
        # Routes with MEV protection
        protected_routes = [
            {'name': 'Flashbots Protect', 'protection': 'FULL', 'note': 'Private mempool'},
            {'name': 'MEV Blocker', 'protection': 'FULL', 'note': 'RPC endpoint'},
            {'name': '1inch Fusion', 'protection': 'PARTIAL', 'note': 'Limit order style'},
            {'name': 'CoW Swap', 'protection': 'FULL', 'note': 'Batch auctions'}
        ]
        
        if trade_size_usd > 10000:
            return {
                'recommended': 'Flashbots Protect or CoW Swap',
                'reason': 'Large trade needs full MEV protection',
                'options': protected_routes
            }
        elif trade_size_usd > 1000:
            return {
                'recommended': '1inch Fusion',
                'reason': 'Medium trade benefits from partial protection',
                'options': protected_routes
            }
        else:
            return {
                'recommended': 'Standard DEX',
                'reason': 'Small trade has low MEV risk',
                'options': protected_routes
            }
    
    def should_trade(self, symbol: str, trade_size_usd: float, 
                     pool_liquidity_usd: float) -> dict:
        """
        Overall check if trade is safe from MEV.
        """
        mempool = self.check_mempool_activity()
        sandwich = self.detect_sandwich_risk(symbol, trade_size_usd, pool_liquidity_usd)
        
        if sandwich['risk'] == 'HIGH' and mempool.get('congested'):
            return {
                'safe': False,
                'reason': 'High sandwich risk + congested mempool',
                'recommendation': 'Wait or use protected route'
            }
        
        if sandwich['risk'] == 'HIGH':
            return {
                'safe': False,
                'reason': sandwich['reason'],
                'recommendation': sandwich['recommendation']
            }
        
        return {
            'safe': True,
            'sandwich_risk': sandwich['risk'],
            'mempool_risk': mempool.get('mev_risk', 'UNKNOWN')
        }
    
    def log_attack(self, symbol: str, attack_type: str, loss_usd: float):
        """
        Log a detected MEV attack for analysis.
        """
        self.recent_attacks.append({
            'symbol': symbol,
            'type': attack_type,
            'loss_usd': loss_usd,
            'timestamp': datetime.now().isoformat()
        })
    
    def get_attack_stats(self) -> dict:
        """
        Get statistics on detected attacks.
        """
        if not self.recent_attacks:
            return {'total_attacks': 0}
        
        return {
            'total_attacks': len(self.recent_attacks),
            'total_loss_usd': sum(a['loss_usd'] for a in self.recent_attacks),
            'attack_types': list(set(a['type'] for a in self.recent_attacks)),
            'recent': self.recent_attacks[-5:]
        }
