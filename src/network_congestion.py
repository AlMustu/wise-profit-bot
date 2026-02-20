"""
Network Congestion Monitor
Real-time gas fee tracking and optimization for blockchain transactions.
"""
import requests
from typing import Dict, Optional
from datetime import datetime, timedelta


class NetworkCongestion:
    """
    Monitors blockchain network congestion and optimizes transaction timing.
    Features:
    - Real-time gas price tracking (ETH, BSC, Polygon)
    - Historical gas analysis
    - Optimal timing recommendations
    - Cost estimation
    """
    
    def __init__(self):
        # Gas thresholds (in gwei)
        self.thresholds = {
            'ethereum': {'low': 20, 'medium': 50, 'high': 100},
            'bsc': {'low': 3, 'medium': 5, 'high': 10},
            'polygon': {'low': 30, 'medium': 100, 'high': 300},
            'arbitrum': {'low': 0.1, 'medium': 0.5, 'high': 1},
        }
        
        # API endpoints
        self.apis = {
            'ethereum': 'https://api.etherscan.io/api?module=gastracker&action=gasoracle',
            'bsc': 'https://api.bscscan.com/api?module=gastracker&action=gasoracle',
            'polygon': 'https://api.polygonscan.com/api?module=gastracker&action=gasoracle',
        }
        
        # Cache
        self.gas_cache: Dict = {}
        self.cache_ttl = 30  # seconds
        self.last_fetch: Dict = {}
        
        # Historical data for pattern analysis
        self.gas_history: Dict = {chain: [] for chain in self.thresholds.keys()}
    
    def get_gas_price(self, chain: str = 'ethereum') -> Dict:
        """
        Get current gas prices for a chain.
        """
        # Check cache
        now = datetime.now()
        if chain in self.last_fetch:
            if (now - self.last_fetch[chain]).seconds < self.cache_ttl:
                return self.gas_cache.get(chain, {})
        
        try:
            if chain in self.apis:
                response = requests.get(self.apis[chain], timeout=5)
                data = response.json()
                
                if data.get('status') == '1':
                    result = data.get('result', {})
                    gas_data = {
                        'safe': float(result.get('SafeGasPrice', 0)),
                        'standard': float(result.get('ProposeGasPrice', 0)),
                        'fast': float(result.get('FastGasPrice', 0)),
                        'base_fee': float(result.get('suggestBaseFee', 0)),
                        'timestamp': now.isoformat()
                    }
                    
                    self.gas_cache[chain] = gas_data
                    self.last_fetch[chain] = now
                    self._record_history(chain, gas_data['standard'])
                    
                    return gas_data
            
            # Fallback: return reasonable defaults
            return self._get_fallback_gas(chain)
            
        except Exception as e:
            print(f"[NETWORK] Error fetching gas for {chain}: {e}")
            return self._get_fallback_gas(chain)
    
    def _get_fallback_gas(self, chain: str) -> Dict:
        """Return fallback gas prices when API fails."""
        defaults = {
            'ethereum': {'safe': 25, 'standard': 35, 'fast': 50},
            'bsc': {'safe': 3, 'standard': 5, 'fast': 7},
            'polygon': {'safe': 50, 'standard': 80, 'fast': 150},
            'arbitrum': {'safe': 0.1, 'standard': 0.2, 'fast': 0.5},
        }
        return defaults.get(chain, {'safe': 30, 'standard': 50, 'fast': 80})
    
    def _record_history(self, chain: str, gas_price: float):
        """Record gas price for pattern analysis."""
        if chain not in self.gas_history:
            self.gas_history[chain] = []
        
        self.gas_history[chain].append({
            'price': gas_price,
            'hour': datetime.now().hour,
            'timestamp': datetime.now().isoformat()
        })
        
        # Keep last 24 hours only
        self.gas_history[chain] = self.gas_history[chain][-288:]  # ~5 min intervals
    
    def check_congestion(self, chain: str = 'ethereum') -> Dict:
        """
        Check current network congestion level.
        """
        gas = self.get_gas_price(chain)
        current = gas.get('standard', 50)
        thresholds = self.thresholds.get(chain, self.thresholds['ethereum'])
        
        if current <= thresholds['low']:
            status = 'CLEAR'
            action = 'PROCEED'
            wait_time = 0
        elif current <= thresholds['medium']:
            status = 'NORMAL'
            action = 'PROCEED'
            wait_time = 0
        elif current <= thresholds['high']:
            status = 'BUSY'
            action = 'WAIT_OPTIONAL'
            wait_time = 15  # minutes
        else:
            status = 'CONGESTED'
            action = 'WAIT_RECOMMENDED'
            wait_time = 30
        
        return {
            'chain': chain,
            'status': status,
            'current_gas': current,
            'thresholds': thresholds,
            'action': action,
            'recommended_wait_minutes': wait_time,
            'cost_multiplier': round(current / thresholds['low'], 2)
        }
    
    def estimate_cost(self, chain: str, gas_limit: int = 21000, 
                      speed: str = 'standard') -> Dict:
        """
        Estimate transaction cost.
        """
        gas_prices = self.get_gas_price(chain)
        gas_price = gas_prices.get(speed, gas_prices.get('standard', 30))
        
        # Native token prices (approximate)
        native_prices = {
            'ethereum': 3000,
            'bsc': 300,
            'polygon': 0.8,
            'arbitrum': 3000,
        }
        
        native_price = native_prices.get(chain, 3000)
        
        cost_gwei = gas_limit * gas_price
        cost_native = cost_gwei / 1e9
        cost_usd = cost_native * native_price
        
        return {
            'gas_limit': gas_limit,
            'gas_price_gwei': gas_price,
            'cost_native': round(cost_native, 6),
            'cost_usd': round(cost_usd, 4),
            'speed': speed
        }
    
    def find_optimal_time(self, chain: str = 'ethereum') -> Dict:
        """
        Analyze historical data to find optimal transaction time.
        """
        history = self.gas_history.get(chain, [])
        
        if len(history) < 10:
            return {
                'optimal_hours': [2, 3, 4, 5],  # Default low-activity hours (UTC)
                'avoid_hours': [14, 15, 16],    # High activity (US market open)
                'note': 'Insufficient data, using defaults'
            }
        
        # Group by hour
        hourly_avg = {}
        for entry in history:
            hour = entry['hour']
            if hour not in hourly_avg:
                hourly_avg[hour] = []
            hourly_avg[hour].append(entry['price'])
        
        # Calculate averages
        hour_prices = {h: sum(p)/len(p) for h, p in hourly_avg.items()}
        
        # Find best and worst hours
        sorted_hours = sorted(hour_prices.items(), key=lambda x: x[1])
        
        best_hours = [h for h, p in sorted_hours[:4]]
        worst_hours = [h for h, p in sorted_hours[-4:]]
        
        return {
            'optimal_hours': best_hours,
            'avoid_hours': worst_hours,
            'hourly_averages': hour_prices,
            'current_hour': datetime.now().hour,
            'recommendation': 'WAIT' if datetime.now().hour in worst_hours else 'PROCEED'
        }
    
    def get_multi_chain_status(self) -> Dict:
        """
        Get congestion status for all supported chains.
        """
        status = {}
        for chain in self.thresholds.keys():
            status[chain] = self.check_congestion(chain)
        return status
    
    def should_wait(self, chain: str = 'ethereum', 
                    max_gas: float = None) -> Dict:
        """
        Simple decision: should we wait or proceed?
        """
        current = self.check_congestion(chain)
        
        if max_gas and current['current_gas'] > max_gas:
            return {
                'wait': True,
                'reason': f"Gas {current['current_gas']} > max {max_gas}",
                'current_gas': current['current_gas']
            }
        
        if current['status'] == 'CONGESTED':
            return {
                'wait': True,
                'reason': 'Network congested',
                'retry_in_minutes': 15
            }
        
        return {
            'wait': False,
            'reason': 'Network clear',
            'current_gas': current['current_gas']
        }
