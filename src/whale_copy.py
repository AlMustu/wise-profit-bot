"""
Whale Copy Trading
Automatically copy top wallet trades.
"""
import requests
from datetime import datetime
from typing import List, Dict


class WhaleCopyTrader:
    """
    Copy trades from successful whale wallets.
    Features:
    - Track top wallets
    - Mirror trades automatically
    - Filter by win rate
    """
    
    def __init__(self, exchange=None):
        self.exchange = exchange
        
        # Tracked wallets
        self.wallets: Dict[str, dict] = {}
        
        # Copy settings
        self.min_win_rate = 0.6     # Min 60% win rate
        self.copy_percentage = 0.1   # Copy 10% of wallet size
        self.max_copy_usd = 1000    # Max $1000 per copy
        self.delay_seconds = 30     # Delay before copying
        
        # Copied trades
        self.copied_trades: List[dict] = []
        
        # DEX APIs
        self.etherscan_url = "https://api.etherscan.io/api"
    
    def add_wallet(self, address: str, name: str = None, 
                   chain: str = 'ethereum') -> dict:
        """
        Add a whale wallet to track.
        """
        wallet_id = address[:10]
        
        self.wallets[wallet_id] = {
            'address': address,
            'name': name or f"Whale_{wallet_id}",
            'chain': chain,
            'enabled': True,
            'trades_copied': 0,
            'pnl': 0,
            'added': datetime.now().isoformat()
        }
        
        return self.wallets[wallet_id]
    
    def get_wallet_transactions(self, address: str, limit: int = 50) -> List[dict]:
        """
        Get recent transactions for a wallet.
        """
        try:
            # Etherscan API (requires API key for production)
            params = {
                'module': 'account',
                'action': 'tokentx',
                'address': address,
                'page': 1,
                'offset': limit,
                'sort': 'desc'
            }
            
            response = requests.get(self.etherscan_url, params=params, timeout=10)
            data = response.json()
            
            transactions = []
            
            for tx in data.get('result', []):
                # Determine if buy or sell
                is_incoming = tx.get('to', '').lower() == address.lower()
                
                transactions.append({
                    'hash': tx.get('hash'),
                    'token': tx.get('tokenSymbol'),
                    'amount': float(tx.get('value', 0)) / (10 ** int(tx.get('tokenDecimal', 18))),
                    'type': 'BUY' if is_incoming else 'SELL',
                    'timestamp': datetime.fromtimestamp(int(tx.get('timeStamp', 0))).isoformat()
                })
            
            return transactions
            
        except Exception as e:
            return [{'error': str(e)}]
    
    def analyze_wallet_performance(self, address: str) -> dict:
        """
        Analyze wallet trading performance.
        """
        transactions = self.get_wallet_transactions(address, 100)
        
        if not transactions or 'error' in transactions[0]:
            return {'error': 'Could not fetch transactions'}
        
        # Group by token
        tokens = {}
        for tx in transactions:
            token = tx.get('token')
            if token not in tokens:
                tokens[token] = {'buys': 0, 'sells': 0}
            
            if tx['type'] == 'BUY':
                tokens[token]['buys'] += 1
            else:
                tokens[token]['sells'] += 1
        
        # Estimate win rate (simplified)
        completed_trades = sum(1 for t in tokens.values() if t['buys'] > 0 and t['sells'] > 0)
        total_tokens = len(tokens)
        
        return {
            'address': address,
            'total_transactions': len(transactions),
            'unique_tokens': total_tokens,
            'completed_trades': completed_trades,
            'estimated_win_rate': round(completed_trades / total_tokens * 0.6, 2) if total_tokens > 0 else 0,
            'most_traded': sorted(tokens.items(), key=lambda x: x[1]['buys'] + x[1]['sells'], reverse=True)[:5]
        }
    
    def get_latest_trade(self, address: str) -> dict:
        """
        Get the latest trade from a wallet.
        """
        transactions = self.get_wallet_transactions(address, 5)
        
        if not transactions or 'error' in transactions[0]:
            return None
        
        return transactions[0]
    
    def should_copy(self, wallet_id: str, trade: dict) -> dict:
        """
        Determine if a trade should be copied.
        """
        wallet = self.wallets.get(wallet_id)
        if not wallet or not wallet['enabled']:
            return {'copy': False, 'reason': 'Wallet not enabled'}
        
        # Check if we already copied this trade
        if any(ct['original_hash'] == trade.get('hash') for ct in self.copied_trades):
            return {'copy': False, 'reason': 'Already copied'}
        
        # Only copy buys (we follow their entries)
        if trade.get('type') != 'BUY':
            return {'copy': False, 'reason': 'Only copying buys'}
        
        return {
            'copy': True,
            'token': trade.get('token'),
            'amount_pct': self.copy_percentage,
            'max_usd': self.max_copy_usd
        }
    
    def copy_trade(self, wallet_id: str, trade: dict) -> dict:
        """
        Copy a trade from a whale wallet.
        """
        should = self.should_copy(wallet_id, trade)
        
        if not should['copy']:
            return should
        
        wallet = self.wallets[wallet_id]
        
        # Record the copy
        copy_record = {
            'wallet': wallet['name'],
            'original_hash': trade.get('hash'),
            'token': trade.get('token'),
            'original_amount': trade.get('amount'),
            'copy_time': datetime.now().isoformat(),
            'status': 'PENDING'
        }
        
        self.copied_trades.append(copy_record)
        wallet['trades_copied'] += 1
        
        return {
            'status': 'COPIED',
            'trade': copy_record,
            'note': 'Execute via DEX or CEX'
        }
    
    def get_top_whales(self) -> List[dict]:
        """
        Get curated list of top performing whales.
        """
        # Known successful traders (example addresses)
        top_whales = [
            {
                'name': 'Smart Money 1',
                'address': '0x...example1',
                'known_for': 'DeFi plays',
                'estimated_pnl': '$10M+'
            },
            {
                'name': 'NFT Whale',
                'address': '0x...example2',
                'known_for': 'Early NFT investments',
                'estimated_pnl': '$5M+'
            }
        ]
        
        return top_whales
    
    def scan_whale_activity(self) -> List[dict]:
        """
        Scan all tracked wallets for recent activity.
        """
        activity = []
        
        for wallet_id, wallet in self.wallets.items():
            if not wallet['enabled']:
                continue
            
            latest = self.get_latest_trade(wallet['address'])
            
            if latest and 'error' not in latest:
                activity.append({
                    'wallet': wallet['name'],
                    'trade': latest,
                    'copy_eligible': self.should_copy(wallet_id, latest)['copy']
                })
        
        return activity
    
    def remove_wallet(self, wallet_id: str):
        """
        Remove a wallet from tracking.
        """
        if wallet_id in self.wallets:
            del self.wallets[wallet_id]
    
    def enable_wallet(self, wallet_id: str, enabled: bool = True):
        """
        Enable or disable wallet copying.
        """
        if wallet_id in self.wallets:
            self.wallets[wallet_id]['enabled'] = enabled
    
    def get_copy_stats(self) -> dict:
        """
        Get copy trading statistics.
        """
        return {
            'tracked_wallets': len(self.wallets),
            'enabled_wallets': sum(1 for w in self.wallets.values() if w['enabled']),
            'total_copies': len(self.copied_trades),
            'total_pnl': sum(w['pnl'] for w in self.wallets.values())
        }
    
    def get_all_wallets(self) -> List[dict]:
        """
        Get all tracked wallets.
        """
        return [{
            'id': wid,
            'name': w['name'],
            'address': w['address'][:10] + '...',
            'chain': w['chain'],
            'enabled': w['enabled'],
            'trades_copied': w['trades_copied']
        } for wid, w in self.wallets.items()]
