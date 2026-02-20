"""
Gas Fee Optimizer
Monitors gas prices for optimal DEX trading execution.
"""
import requests
from datetime import datetime


class GasOptimizer:
    """
    Monitors and optimizes gas fees for DEX transactions.
    Primarily for Ethereum-based trading.
    """
    
    def __init__(self):
        # Etherscan Gas API
        self.etherscan_url = "https://api.etherscan.io/api"
        self.etherscan_key = ""  # Optional API key
        
        # Gas thresholds (in Gwei)
        self.max_gas_gwei = 50      # Don't trade above this
        self.optimal_gas_gwei = 25  # Ideal gas level
        self.low_gas_gwei = 15      # Great time to trade
        
        # Gas station APIs
        self.gas_apis = {
            'eth': "https://api.etherscan.io/api?module=gastracker&action=gasoracle",
            'polygon': "https://gasstation-mainnet.matic.network/v2",
            'bsc': "https://api.bscscan.com/api?module=gastracker&action=gasoracle"
        }
    
    def get_eth_gas(self) -> dict:
        """
        Get current Ethereum gas prices.
        """
        try:
            response = requests.get(self.gas_apis['eth'], timeout=5)
            data = response.json()
            
            if data.get('status') == '1':
                result = data['result']
                return {
                    'slow': int(result.get('SafeGasPrice', 0)),
                    'standard': int(result.get('ProposeGasPrice', 0)),
                    'fast': int(result.get('FastGasPrice', 0)),
                    'network': 'ethereum'
                }
            
            # Fallback to ETH Gas Station
            return self._get_ethgasstation()
            
        except Exception as e:
            print(f"[GAS] Error: {e}")
            return {'slow': 30, 'standard': 35, 'fast': 45, 'network': 'ethereum'}
    
    def _get_ethgasstation(self) -> dict:
        """
        Fallback gas price from ETH Gas Station.
        """
        try:
            url = "https://ethgasstation.info/api/ethgasAPI.json"
            response = requests.get(url, timeout=5)
            data = response.json()
            
            return {
                'slow': int(data.get('safeLow', 30) / 10),
                'standard': int(data.get('average', 35) / 10),
                'fast': int(data.get('fast', 50) / 10),
                'network': 'ethereum'
            }
        except:
            return {'slow': 30, 'standard': 35, 'fast': 45, 'network': 'ethereum'}
    
    def get_polygon_gas(self) -> dict:
        """
        Get Polygon (MATIC) gas prices.
        """
        try:
            response = requests.get(self.gas_apis['polygon'], timeout=5)
            data = response.json()
            
            return {
                'slow': int(data.get('safeLow', {}).get('maxFee', 30)),
                'standard': int(data.get('standard', {}).get('maxFee', 35)),
                'fast': int(data.get('fast', {}).get('maxFee', 50)),
                'network': 'polygon'
            }
        except Exception as e:
            return {'slow': 30, 'standard': 50, 'fast': 100, 'network': 'polygon'}
    
    def get_bsc_gas(self) -> dict:
        """
        Get Binance Smart Chain gas prices.
        """
        try:
            response = requests.get(self.gas_apis['bsc'], timeout=5)
            data = response.json()
            
            if data.get('status') == '1':
                result = data['result']
                return {
                    'slow': int(result.get('SafeGasPrice', 5)),
                    'standard': int(result.get('ProposeGasPrice', 5)),
                    'fast': int(result.get('FastGasPrice', 6)),
                    'network': 'bsc'
                }
        except:
            pass
        
        return {'slow': 5, 'standard': 5, 'fast': 6, 'network': 'bsc'}
    
    def get_all_gas_prices(self) -> dict:
        """
        Get gas prices for all supported networks.
        """
        return {
            'ethereum': self.get_eth_gas(),
            'polygon': self.get_polygon_gas(),
            'bsc': self.get_bsc_gas(),
            'timestamp': datetime.now().isoformat()
        }
    
    def should_trade(self, network: str = 'ethereum') -> dict:
        """
        Check if gas prices are favorable for trading.
        """
        if network == 'ethereum':
            gas = self.get_eth_gas()
        elif network == 'polygon':
            gas = self.get_polygon_gas()
        elif network == 'bsc':
            gas = self.get_bsc_gas()
        else:
            return {'trade': True, 'reason': 'Network not monitored'}
        
        current = gas['standard']
        
        if current <= self.low_gas_gwei:
            return {
                'trade': True,
                'priority': 'HIGH',
                'reason': f"Low gas: {current} Gwei",
                'gas': gas
            }
        elif current <= self.optimal_gas_gwei:
            return {
                'trade': True,
                'priority': 'NORMAL',
                'reason': f"Good gas: {current} Gwei",
                'gas': gas
            }
        elif current <= self.max_gas_gwei:
            return {
                'trade': True,
                'priority': 'LOW',
                'reason': f"Elevated gas: {current} Gwei - consider waiting",
                'gas': gas
            }
        else:
            return {
                'trade': False,
                'priority': 'WAIT',
                'reason': f"High gas: {current} Gwei > {self.max_gas_gwei} limit",
                'gas': gas
            }
    
    def estimate_tx_cost(self, network: str = 'ethereum', gas_limit: int = 200000) -> dict:
        """
        Estimate transaction cost in USD.
        """
        if network == 'ethereum':
            gas = self.get_eth_gas()
            eth_price = self._get_eth_price()
        else:
            return {'cost_usd': 0, 'network': network}
        
        gas_price_eth = gas['standard'] * gas_limit / 1e9
        cost_usd = gas_price_eth * eth_price
        
        return {
            'gas_limit': gas_limit,
            'gas_price_gwei': gas['standard'],
            'cost_eth': round(gas_price_eth, 6),
            'cost_usd': round(cost_usd, 2),
            'network': network
        }
    
    def _get_eth_price(self) -> float:
        """
        Get current ETH price.
        """
        try:
            url = "https://api.coingecko.com/api/v3/simple/price?ids=ethereum&vs_currencies=usd"
            response = requests.get(url, timeout=5)
            return response.json()['ethereum']['usd']
        except:
            return 2000  # Fallback
    
    def get_best_trading_window(self, hours: int = 24) -> dict:
        """
        Analyze historical gas patterns to find optimal trading windows.
        
        Generally: Gas is lowest during weekends and late night UTC.
        """
        now = datetime.now()
        hour = now.hour
        weekday = now.weekday()
        
        # Heuristics based on typical patterns
        if weekday in [5, 6]:  # Weekend
            window = 'OPTIMAL'
            reason = "Weekend - typically lower gas"
        elif 0 <= hour < 6:  # Late night UTC
            window = 'GOOD'
            reason = "Off-peak hours"
        elif 14 <= hour < 18:  # US market hours
            window = 'POOR'
            reason = "Peak US trading hours"
        else:
            window = 'NORMAL'
            reason = "Standard hours"
        
        return {
            'current_window': window,
            'reason': reason,
            'best_hours_utc': "2:00-6:00 UTC",
            'best_days': "Saturday, Sunday"
        }
