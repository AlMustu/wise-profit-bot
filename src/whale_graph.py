"""
Whale Alert Graph
Graph analysis of large wallet flows and connections.
"""
import requests
from typing import Dict, List, Optional, Set
from datetime import datetime, timedelta
from collections import defaultdict


class WhaleGraph:
    """
    Network graph analysis of whale wallet movements.
    Features:
    - Large transfer tracking
    - Wallet connection mapping
    - Accumulation/Distribution detection
    - Exchange flow analysis
    """
    
    def __init__(self):
        # Graph structure
        self.nodes: Set[str] = set()
        self.edges: List[Dict] = []
        
        # Labeled addresses
        self.known_addresses = {
            # Exchanges (deposit = selling pressure)
            '0xBE0eB53F46cd790Cd13851d5EFf43D12404d33E8': {'label': 'Binance', 'type': 'exchange'},
            '0x71660c4005BA85c37ccec55d0C4493E66Fe775d3': {'label': 'Coinbase', 'type': 'exchange'},
            '0x267be1C1D684F78cb4F6a176C4911b741E4Ffdc0': {'label': 'Kraken', 'type': 'exchange'},
            '0xFBb1b73C4f0BDa4f67dcA266ce6Ef42f520fBB98': {'label': 'Bitfinex', 'type': 'exchange'},
            
            # Known whales
            '0x40B38765696e3d5d8d9d834D8AaD4bB6e418E489': {'label': 'Jump Trading', 'type': 'whale'},
            '0x28C6c06298d514Db089934071355E5743bf21d60': {'label': 'Binance Hot', 'type': 'exchange'},
        }
        
        # Thresholds
        self.whale_threshold_eth = 100  # ETH
        self.whale_threshold_btc = 10   # BTC
        
        # Analytics cache
        self.flow_stats: Dict = {}
        self.last_analysis: Optional[datetime] = None
    
    def add_transfer(self, from_addr: str, to_addr: str, amount: float, 
                     token: str = 'ETH', tx_hash: str = None):
        """
        Add a transfer to the graph.
        """
        from_addr = from_addr.lower()
        to_addr = to_addr.lower()
        
        self.nodes.add(from_addr)
        self.nodes.add(to_addr)
        
        edge = {
            'from': from_addr,
            'to': to_addr,
            'amount': amount,
            'token': token,
            'tx_hash': tx_hash,
            'timestamp': datetime.now().isoformat(),
            'from_label': self._get_label(from_addr),
            'to_label': self._get_label(to_addr)
        }
        
        self.edges.append(edge)
        return edge
    
    def _get_label(self, address: str) -> str:
        """Get human-readable label for address."""
        info = self.known_addresses.get(address.lower())
        if info:
            return info['label']
        return address[:8] + '...'
    
    def fetch_whale_transfers(self, min_value_usd: float = 1000000) -> List[Dict]:
        """
        Fetch recent whale transfers from Whale Alert API.
        """
        try:
            # Whale Alert API (requires API key for full access)
            # Using public transactions endpoint
            response = requests.get(
                'https://api.whale-alert.io/v1/transactions',
                params={
                    'api_key': 'demo',  # Replace with real key
                    'min_value': min_value_usd,
                    'limit': 50
                },
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                transfers = []
                
                for tx in data.get('transactions', []):
                    transfer = {
                        'from': tx.get('from', {}).get('address', 'unknown'),
                        'to': tx.get('to', {}).get('address', 'unknown'),
                        'amount': tx.get('amount', 0),
                        'amount_usd': tx.get('amount_usd', 0),
                        'token': tx.get('symbol', 'UNKNOWN'),
                        'blockchain': tx.get('blockchain', 'unknown'),
                        'tx_hash': tx.get('hash'),
                        'timestamp': tx.get('timestamp')
                    }
                    
                    # Add to our graph
                    self.add_transfer(
                        transfer['from'], 
                        transfer['to'], 
                        transfer['amount'],
                        transfer['token'],
                        transfer['tx_hash']
                    )
                    
                    transfers.append(transfer)
                
                return transfers
            
        except Exception as e:
            print(f"[WHALE] Error fetching transfers: {e}")
        
        return []
    
    def detect_accumulation(self, address: str = None) -> Dict:
        """
        Detect if a wallet or the market is in accumulation phase.
        """
        if not self.edges:
            return {'status': 'UNKNOWN', 'reason': 'No transfer data'}
        
        # Analyze inflows vs outflows
        inflows = defaultdict(float)
        outflows = defaultdict(float)
        
        for edge in self.edges:
            outflows[edge['from']] += edge['amount']
            inflows[edge['to']] += edge['amount']
        
        if address:
            address = address.lower()
            net_flow = inflows.get(address, 0) - outflows.get(address, 0)
            
            return {
                'address': address,
                'label': self._get_label(address),
                'inflow': inflows.get(address, 0),
                'outflow': outflows.get(address, 0),
                'net_flow': net_flow,
                'status': 'ACCUMULATING' if net_flow > 0 else 'DISTRIBUTING'
            }
        
        # Overall market analysis
        exchange_inflow = sum(inflows.get(addr, 0) for addr in self.known_addresses 
                             if self.known_addresses[addr]['type'] == 'exchange')
        exchange_outflow = sum(outflows.get(addr, 0) for addr in self.known_addresses 
                              if self.known_addresses[addr]['type'] == 'exchange')
        
        net_exchange_flow = exchange_inflow - exchange_outflow
        
        if net_exchange_flow > 0:
            status = 'SELLING_PRESSURE'
            signal = 'BEARISH'
        elif net_exchange_flow < 0:
            status = 'ACCUMULATION'
            signal = 'BULLISH'
        else:
            status = 'NEUTRAL'
            signal = 'NEUTRAL'
        
        return {
            'exchange_inflow': exchange_inflow,
            'exchange_outflow': exchange_outflow,
            'net_exchange_flow': net_exchange_flow,
            'status': status,
            'signal': signal,
            'total_transfers': len(self.edges)
        }
    
    def find_connected_wallets(self, address: str, depth: int = 2) -> List[str]:
        """
        Find wallets connected to a given address.
        """
        address = address.lower()
        connected = set()
        to_check = {address}
        checked = set()
        
        for _ in range(depth):
            new_to_check = set()
            for addr in to_check:
                if addr in checked:
                    continue
                checked.add(addr)
                
                for edge in self.edges:
                    if edge['from'] == addr:
                        connected.add(edge['to'])
                        new_to_check.add(edge['to'])
                    if edge['to'] == addr:
                        connected.add(edge['from'])
                        new_to_check.add(edge['from'])
            
            to_check = new_to_check
        
        connected.discard(address)
        return list(connected)
    
    def identify_whales(self) -> List[Dict]:
        """
        Identify whale addresses from transfer patterns.
        """
        # Sum up total volume per address
        volumes = defaultdict(float)
        tx_counts = defaultdict(int)
        
        for edge in self.edges:
            volumes[edge['from']] += edge['amount']
            volumes[edge['to']] += edge['amount']
            tx_counts[edge['from']] += 1
            tx_counts[edge['to']] += 1
        
        # Sort by volume
        sorted_addrs = sorted(volumes.items(), key=lambda x: x[1], reverse=True)
        
        whales = []
        for addr, volume in sorted_addrs[:20]:  # Top 20
            info = self.known_addresses.get(addr, {})
            whales.append({
                'address': addr,
                'label': info.get('label', 'Unknown Whale'),
                'type': info.get('type', 'whale'),
                'total_volume': volume,
                'transaction_count': tx_counts[addr]
            })
        
        return whales
    
    def get_flow_summary(self) -> Dict:
        """
        Get summary of all tracked flows.
        """
        if not self.edges:
            return {'status': 'NO_DATA', 'total_transfers': 0}
        
        total_volume = sum(e['amount'] for e in self.edges)
        
        # Count by direction
        to_exchange = sum(1 for e in self.edges 
                         if e['to'] in self.known_addresses and 
                         self.known_addresses[e['to']]['type'] == 'exchange')
        from_exchange = sum(1 for e in self.edges 
                           if e['from'] in self.known_addresses and 
                           self.known_addresses[e['from']]['type'] == 'exchange')
        
        accumulation = self.detect_accumulation()
        
        return {
            'total_transfers': len(self.edges),
            'total_volume': total_volume,
            'unique_wallets': len(self.nodes),
            'transfers_to_exchange': to_exchange,
            'transfers_from_exchange': from_exchange,
            'market_signal': accumulation.get('signal', 'NEUTRAL'),
            'top_whales': self.identify_whales()[:5]
        }
    
    def clear_old_data(self, hours: int = 24):
        """
        Remove transfers older than specified hours.
        """
        cutoff = datetime.now() - timedelta(hours=hours)
        
        self.edges = [
            e for e in self.edges 
            if datetime.fromisoformat(e['timestamp']) > cutoff
        ]
        
        # Rebuild nodes
        self.nodes = set()
        for edge in self.edges:
            self.nodes.add(edge['from'])
            self.nodes.add(edge['to'])
