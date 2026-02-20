"""
MEV Protection
Anti-sandwich attack and front-running protection for DEX trades.
"""
import requests
import time
from typing import Dict, Optional
from datetime import datetime


class MEVProtection:
    """
    Protects DEX trades from MEV (Maximal Extractable Value) attacks.
    Features:
    - Sandwich attack detection
    - Private transaction submission via Flashbots
    - Slippage analysis
    - Gas price optimization to avoid being front-run
    """
    
    def __init__(self):
        self.max_slippage = 0.005  # 0.5%
        self.gas_multiplier = 1.1  # Pay 10% more for faster inclusion
        
        # MEV protection RPC endpoints
        self.protected_rpcs = {
            'ethereum': 'https://rpc.flashbots.net',
            'bsc': 'https://api.nodereal.io/v1/bsc-mev-protect',
            'polygon': 'https://polygon-zkevm-mev-protect-rpc.blockpi.network/v1/rpc/public'
        }
        
        # Tracking
        self.protected_txs: list = []
        self.detected_attacks: list = []
    
    def analyze_mempool(self, pending_tx: Dict) -> Dict:
        """
        Analyze pending transaction for MEV vulnerability.
        """
        value = pending_tx.get('value', 0)
        gas_price = pending_tx.get('gas_price', 0)
        to_address = pending_tx.get('to', '')
        
        # Check if it's a DEX swap (common router addresses)
        dex_routers = [
            '0x7a250d5630B4cF539739dF2C5dAcb4c659F2488D',  # Uniswap V2
            '0xE592427A0AEce92De3Edee1F18E0157C05861564',  # Uniswap V3
            '0x10ED43C718714eb63d5aA57B78B54704E256024E',  # PancakeSwap
        ]
        
        is_dex_tx = to_address.lower() in [r.lower() for r in dex_routers]
        
        # Calculate vulnerability score
        vulnerability_score = 0
        reasons = []
        
        if is_dex_tx:
            vulnerability_score += 30
            reasons.append("DEX swap detected")
        
        if value > 0.1:  # ETH value in transaction
            vulnerability_score += 20
            reasons.append(f"High value: {value} ETH")
        
        if gas_price < 30:  # Low gas = easy to front-run
            vulnerability_score += 25
            reasons.append("Low gas price (front-run risk)")
        
        return {
            'is_vulnerable': vulnerability_score > 50,
            'vulnerability_score': vulnerability_score,
            'reasons': reasons,
            'recommendation': 'USE_FLASHBOTS' if vulnerability_score > 50 else 'PUBLIC_OK'
        }
    
    def check_sandwich_risk(self, token_address: str, amount_usd: float, 
                            liquidity_usd: float) -> Dict:
        """
        Check if a trade is at risk of sandwich attack.
        """
        if liquidity_usd == 0:
            return {'risk': 'EXTREME', 'reason': 'No liquidity data'}
        
        # Price impact estimation
        price_impact = (amount_usd / liquidity_usd) * 100
        
        if price_impact > 5:
            risk_level = 'EXTREME'
            action = 'ABORT_OR_SPLIT'
        elif price_impact > 2:
            risk_level = 'HIGH'
            action = 'USE_FLASHBOTS'
        elif price_impact > 0.5:
            risk_level = 'MEDIUM'
            action = 'CONSIDER_FLASHBOTS'
        else:
            risk_level = 'LOW'
            action = 'PUBLIC_OK'
        
        return {
            'risk': risk_level,
            'price_impact_pct': round(price_impact, 2),
            'action': action,
            'recommended_slippage': min(price_impact * 1.5, 10),
            'split_suggestion': int(amount_usd / 1000) + 1 if price_impact > 2 else 1
        }
    
    def get_protected_rpc(self, chain: str = 'ethereum') -> str:
        """
        Get MEV-protected RPC endpoint for chain.
        """
        return self.protected_rpcs.get(chain, self.protected_rpcs['ethereum'])
    
    def simulate_trade(self, token_in: str, token_out: str, amount: float,
                       dex: str = 'uniswap') -> Dict:
        """
        Simulate trade to detect potential MEV extraction.
        """
        # In production, this would use Tenderly or similar simulation API
        simulated_output = amount * 0.997  # Assume 0.3% fee
        
        # Check for suspicious price deviation
        slippage_observed = 0.003  # Mock: would come from simulation
        
        is_suspicious = slippage_observed > self.max_slippage * 2
        
        return {
            'simulated': True,
            'expected_output': simulated_output,
            'slippage_observed': slippage_observed,
            'mev_detected': is_suspicious,
            'safe_to_execute': not is_suspicious
        }
    
    def build_flashbots_bundle(self, transactions: list) -> Dict:
        """
        Build a Flashbots bundle for private submission.
        """
        bundle = {
            'jsonrpc': '2.0',
            'method': 'eth_sendBundle',
            'params': [{
                'txs': transactions,
                'blockNumber': 'latest',
                'minTimestamp': int(time.time()),
                'maxTimestamp': int(time.time()) + 300  # 5 min window
            }],
            'id': 1
        }
        
        return {
            'bundle': bundle,
            'instructions': [
                '1. Sign all transactions with your private key',
                '2. Submit to Flashbots relay',
                '3. Bundle will be included privately (no mempool exposure)'
            ]
        }
    
    def calculate_optimal_gas(self, base_gas: int, urgency: str = 'medium') -> Dict:
        """
        Calculate optimal gas to avoid being front-run while not overpaying.
        """
        multipliers = {
            'low': 1.0,
            'medium': 1.1,
            'high': 1.3,
            'urgent': 1.5
        }
        
        multiplier = multipliers.get(urgency, 1.1)
        optimal_gas = int(base_gas * multiplier)
        
        return {
            'base_gas': base_gas,
            'optimal_gas': optimal_gas,
            'multiplier': multiplier,
            'tip': 'Higher gas reduces front-run risk but costs more'
        }
    
    def log_attack_detection(self, tx_hash: str, attack_type: str, 
                              attacker: str = None):
        """
        Log detected MEV attack for analysis.
        """
        attack = {
            'timestamp': datetime.now().isoformat(),
            'tx_hash': tx_hash,
            'attack_type': attack_type,
            'attacker': attacker,
            'status': 'DETECTED'
        }
        
        self.detected_attacks.append(attack)
        print(f"[MEV] Attack detected: {attack_type} on tx {tx_hash[:10]}...")
        
        return attack
    
    def get_stats(self) -> Dict:
        """
        Get MEV protection statistics.
        """
        return {
            'protected_transactions': len(self.protected_txs),
            'attacks_detected': len(self.detected_attacks),
            'attack_types': self._count_attack_types(),
            'savings_estimated_usd': self._estimate_savings()
        }
    
    def _count_attack_types(self) -> Dict:
        types = {}
        for attack in self.detected_attacks:
            t = attack.get('attack_type', 'unknown')
            types[t] = types.get(t, 0) + 1
        return types
    
    def _estimate_savings(self) -> float:
        # Rough estimate: each avoided attack saves ~$50-500
        return len(self.detected_attacks) * 100
