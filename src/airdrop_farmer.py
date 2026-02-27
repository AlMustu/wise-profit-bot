"""
Automated Airdrop Farmer
Automates low-value, high-frequency EVM transactions across Layer 2 chains
(e.g., Base, ZKsync, Linea, Scroll) to build wallet interaction history.
"""
import time
import random
import os
import json
from datetime import datetime
from typing import Dict, List
import logging

class AirdropFarmer:
    """
    Tier 4 Module: Airdrop Farming
    Randomizes interactions across cheap EVM chains to qualify for future airdrops.
    """
    
    # Supported Networks & RPCs
    NETWORKS = {
        'base': 'https://mainnet.base.org',
        'zksync': 'https://mainnet.era.zksync.io',
        'linea': 'https://rpc.linea.build',
        'scroll': 'https://rpc.scroll.io'
    }

    def __init__(self, wallet_address: str = None):
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger("AirdropFarmer")
        
        # Read from runtime config if available
        import src.config as cfg
        self.enabled = getattr(cfg, 'STRATEGY_AIRDROP', False)
        
        self.private_key = os.getenv('EVM_PRIVATE_KEY', '')
        self.wallet_address = wallet_address or ''
        
        self.web3_instances = {}
        self.active_chains = []
        
        self.activities: List[dict] = []
        
        if self.enabled:
             self._init_web3()
    
    def _init_web3(self):
        """Initializes Web3 connections for active networks."""
        try:
            from web3 import Web3
            from eth_account import Account
            
            if self.private_key:
                account = Account.from_key(self.private_key)
                self.wallet_address = account.address
                self.logger.info(f"[Airdrop] Master Wallet: {self.wallet_address}")
            else:
                self.logger.info("[Airdrop] Running in simulation mode (No EVM_PRIVATE_KEY)")
            
            for chain, rpc_url in self.NETWORKS.items():
                w3 = Web3(Web3.HTTPProvider(rpc_url))
                if w3.is_connected():
                    self.web3_instances[chain] = w3
                    self.active_chains.append(chain)
                    self.logger.info(f"[Airdrop] Connected to {chain.capitalize()}")
                    
        except ImportError:
            self.logger.warning("[Airdrop] 'web3' package not installed. Run 'pip install web3'")
        except Exception as e:
             self.logger.error(f"[Airdrop] Initialization error: {e}")

    def get_wallet_balances(self) -> Dict[str, float]:
        """Gets native token balance across all connected chains."""
        balances = {}
        if not self.wallet_address:
            return balances
            
        for chain, w3 in self.web3_instances.items():
            try:
                balance_wei = w3.eth.get_balance(self.wallet_address)
                balances[chain] = w3.from_wei(balance_wei, 'ether')
            except Exception as e:
                balances[chain] = 0.0
                
        return balances

    def simulate_random_interaction(self, chain_name: str) -> Dict:
        """
        Simulates an interaction (Wrap ETH, Send to self, etc).
        In a production environment, this builds the actual transaction given private keys.
        """
        if chain_name not in self.web3_instances:
            return {'success': False, 'error': 'Chain not connected'}
            
        w3 = self.web3_instances[chain_name]
        
        try:
            # Check gas prices
            gas_price = w3.eth.gas_price
            gwei = float(w3.from_wei(gas_price, 'gwei'))
            
            # If network is congested, skip
            if gwei > 50: 
                return {'success': False, 'error': f'Gas too high: {gwei:.2f} Gwei'}
                
            actions = ['Wrap_ETH', 'Send_Self', 'Approve_Token', 'Mint_NFT']
            action = random.choice(actions)
            
            tx_data = {
                'protocol': chain_name,
                'action': action,
                'status': 'SIMULATED',
                'gas_gwei': gwei,
                'timestamp': datetime.now().isoformat(),
                'tx_hash': f"0x{random.randbytes(32).hex()}",
                'volume': random.uniform(5, 50)
            }
            
            self.logger.info(f"[Airdrop] Executing {action} on {chain_name} at {gwei:.2f} Gwei")
            self.activities.append(tx_data)
            return {'success': True, 'data': tx_data}
            
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def farm(self):
        """
        Main loop hook called periodically by the bot engine.
        Randomly interacts with a chain if enabled.
        """
        import src.config as cfg
        self.enabled = getattr(cfg, 'STRATEGY_AIRDROP', False)
        
        if not self.enabled or not self.active_chains:
            return None
            
        # 10% chance to farm on a given tick to maintain "human-like" randomness
        if random.random() > 0.10:
             return None
             
        # Pick a random chain
        target_chain = random.choice(self.active_chains)
        
        self.logger.info(f"[Airdrop] Initiating farming routine on {target_chain}...")
        
        # Execute interaction
        result = self.simulate_random_interaction(target_chain)
        return result
        
    def get_activity_summary(self) -> dict:
        """
        Get summary of farming activities for the frontend dashboard.
        """
        by_protocol = {}
        
        for activity in self.activities:
            proto = activity.get('protocol', 'unknown')
            if proto not in by_protocol:
                by_protocol[proto] = {'count': 0, 'volume': 0}
            
            by_protocol[proto]['count'] += 1
            by_protocol[proto]['volume'] += activity.get('volume', 0)
        
        return {
            'total_activities': len(self.activities),
            'by_protocol': by_protocol,
            'total_volume': sum(a.get('volume', 0) for a in self.activities)
        }
