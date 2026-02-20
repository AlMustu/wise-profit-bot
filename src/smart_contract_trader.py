"""
Smart Contract Direct Trading
Trade directly on-chain for faster execution.
"""
import json
from datetime import datetime


class SmartContractTrader:
    """
    Direct blockchain trading via smart contracts.
    Features:
    - Uniswap/Sushiswap direct swaps
    - MEV-protected transactions
    - Gas optimization
    """
    
    def __init__(self, web3_provider: str = None, private_key: str = None):
        self.web3 = None
        self.account = None
        
        # DEX Router addresses
        self.routers = {
            'uniswap_v2': '0x7a250d5630B4cF539739dF2C5dAcb4c659F2488D',
            'uniswap_v3': '0xE592427A0AEce92De3Edee1F18E0157C05861564',
            'sushiswap': '0xd9e1cE17f2641f24aE83637ab66a2cca9C378B9F',
            'pancakeswap': '0x10ED43C718714eb63d5aA57B78B54704E256024E'
        }
        
        # Common token addresses
        self.tokens = {
            'WETH': '0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2',
            'USDT': '0xdAC17F958D2ee523a2206206994597C13D831ec7',
            'USDC': '0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48',
            'WBTC': '0x2260FAC5E5542a773Aa44fBCfeDf7C193bc2C599'
        }
        
        # Settings
        self.default_slippage = 0.5  # 0.5%
        self.gas_limit = 300000
        self.priority_fee = 2  # Gwei
        
        self._init_web3(web3_provider, private_key)
    
    def _init_web3(self, provider: str, private_key: str):
        """
        Initialize Web3 connection.
        """
        if not provider:
            return
        
        try:
            from web3 import Web3
            
            self.web3 = Web3(Web3.HTTPProvider(provider))
            
            if private_key:
                self.account = self.web3.eth.account.from_key(private_key)
                print(f"[WEB3] Connected as {self.account.address[:10]}...")
            
            print(f"[WEB3] Connected to {provider[:30]}...")
            
        except ImportError:
            print("[WEB3] web3 not installed. Run: pip install web3")
        except Exception as e:
            print(f"[WEB3] Error: {e}")
    
    def get_price(self, token_in: str, token_out: str, 
                  amount_in: float, dex: str = 'uniswap_v2') -> dict:
        """
        Get swap price quote.
        """
        if not self.web3:
            return {'error': 'Web3 not initialized'}
        
        try:
            router_address = self.routers.get(dex)
            
            # Simplified - would need actual ABI
            return {
                'token_in': token_in,
                'token_out': token_out,
                'amount_in': amount_in,
                'dex': dex,
                'note': 'Price fetching requires router ABI'
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def swap(self, token_in: str, token_out: str, amount_in: float,
             slippage: float = None, dex: str = 'uniswap_v2') -> dict:
        """
        Execute token swap on DEX.
        """
        if not self.web3 or not self.account:
            return {'error': 'Web3 or account not initialized'}
        
        slippage = slippage or self.default_slippage
        
        # Build transaction
        tx = {
            'from': self.account.address,
            'token_in': token_in,
            'token_out': token_out,
            'amount_in': amount_in,
            'slippage': slippage,
            'dex': dex,
            'status': 'PENDING',
            'timestamp': datetime.now().isoformat()
        }
        
        # Actual swap would require:
        # 1. Token approval
        # 2. Router contract interaction
        # 3. Transaction signing and broadcasting
        
        return {
            'transaction': tx,
            'note': 'Requires full Web3 integration',
            'setup': 'Add WEB3_PROVIDER_URL and PRIVATE_KEY to .env'
        }
    
    def swap_eth_for_token(self, token_out: str, eth_amount: float,
                          dex: str = 'uniswap_v2') -> dict:
        """
        Swap ETH for a token.
        """
        return self.swap('ETH', token_out, eth_amount, dex=dex)
    
    def swap_token_for_eth(self, token_in: str, token_amount: float,
                          dex: str = 'uniswap_v2') -> dict:
        """
        Swap a token for ETH.
        """
        return self.swap(token_in, 'ETH', token_amount, dex=dex)
    
    def approve_token(self, token_address: str, spender: str, 
                      amount: float = None) -> dict:
        """
        Approve token spending.
        """
        if not self.web3 or not self.account:
            return {'error': 'Web3 not initialized'}
        
        # Max approval if no amount specified
        if amount is None:
            amount = 2**256 - 1  # MaxUint256
        
        return {
            'token': token_address,
            'spender': spender,
            'amount': 'MAX' if amount == 2**256 - 1 else amount,
            'status': 'PENDING',
            'note': 'Requires Web3 transaction'
        }
    
    def get_token_balance(self, token_address: str) -> dict:
        """
        Get token balance.
        """
        if not self.web3 or not self.account:
            return {'error': 'Web3 not initialized'}
        
        # Would call balanceOf on token contract
        return {
            'token': token_address,
            'wallet': self.account.address if self.account else None,
            'note': 'Requires token ABI'
        }
    
    def get_eth_balance(self) -> dict:
        """
        Get ETH balance.
        """
        if not self.web3 or not self.account:
            return {'error': 'Web3 not initialized'}
        
        try:
            balance = self.web3.eth.get_balance(self.account.address)
            eth_balance = self.web3.from_wei(balance, 'ether')
            
            return {
                'address': self.account.address,
                'balance_eth': float(eth_balance),
                'balance_wei': balance
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def estimate_gas(self, token_in: str, token_out: str, 
                     amount: float) -> dict:
        """
        Estimate gas for a swap.
        """
        # Typical gas estimates
        estimates = {
            'uniswap_v2': 150000,
            'uniswap_v3': 180000,
            'sushiswap': 150000
        }
        
        try:
            gas_price = self.web3.eth.gas_price if self.web3 else 30 * 10**9
            gas_price_gwei = gas_price / 10**9
            
            return {
                'gas_limit': self.gas_limit,
                'gas_price_gwei': round(gas_price_gwei, 2),
                'estimated_cost_eth': round(self.gas_limit * gas_price / 10**18, 6)
            }
            
        except:
            return {
                'gas_limit': self.gas_limit,
                'note': 'Could not fetch gas price'
            }
    
    def send_private_transaction(self, tx: dict) -> dict:
        """
        Send transaction via private mempool (MEV protection).
        """
        # Flashbots integration
        return {
            'transaction': tx,
            'method': 'Flashbots',
            'mev_protected': True,
            'note': 'Requires Flashbots integration'
        }
    
    def get_best_route(self, token_in: str, token_out: str, 
                       amount: float) -> dict:
        """
        Find best swap route across DEXes.
        """
        # Would query multiple DEXes
        return {
            'token_in': token_in,
            'token_out': token_out,
            'amount': amount,
            'best_dex': 'uniswap_v2',
            'note': 'Route optimization requires 1inch or Paraswap API'
        }
    
    def is_connected(self) -> bool:
        """
        Check if Web3 is connected.
        """
        return self.web3 is not None and self.web3.is_connected()
    
    def get_status(self) -> dict:
        """
        Get connection status.
        """
        return {
            'connected': self.is_connected(),
            'account': self.account.address[:10] + '...' if self.account else None,
            'chain_id': self.web3.eth.chain_id if self.web3 else None
        }
