"""
Cross-Chain Arbitrage Detector
Monitors price differences across blockchains for arbitrage opportunities.
"""
import requests
from datetime import datetime


class CrossChainArbitrage:
    """
    Detects cross-chain arbitrage opportunities.
    Features:
    - ETH ↔ BSC ↔ Polygon price gaps
    - Bridge monitoring
    - Gas-adjusted profit calculation
    """
    
    def __init__(self):
        # Chain configurations
        self.chains = {
            'ethereum': {'name': 'Ethereum', 'gas_token': 'ETH', 'avg_gas_usd': 15},
            'bsc': {'name': 'BSC', 'gas_token': 'BNB', 'avg_gas_usd': 0.5},
            'polygon': {'name': 'Polygon', 'gas_token': 'MATIC', 'avg_gas_usd': 0.05},
            'arbitrum': {'name': 'Arbitrum', 'gas_token': 'ETH', 'avg_gas_usd': 1},
            'avalanche': {'name': 'Avalanche', 'gas_token': 'AVAX', 'avg_gas_usd': 0.5}
        }
        
        # Bridge costs (approximate)
        self.bridge_costs = {
            ('ethereum', 'bsc'): 20,
            ('ethereum', 'polygon'): 10,
            ('ethereum', 'arbitrum'): 5,
            ('bsc', 'polygon'): 2,
        }
        
        self.min_profit_usd = 50  # Minimum profit to consider
    
    def get_token_price(self, token: str, chain: str) -> float:
        """
        Get token price on a specific chain from DexScreener.
        """
        try:
            url = f"https://api.dexscreener.com/latest/dex/search?q={token}"
            response = requests.get(url, timeout=5)
            data = response.json()
            
            for pair in data.get('pairs', []):
                if pair.get('chainId') == chain:
                    return float(pair.get('priceUsd', 0) or 0)
            
            return 0
        except:
            return 0
    
    def get_all_chain_prices(self, token: str) -> dict:
        """
        Get token price across all chains.
        """
        prices = {}
        
        for chain in self.chains.keys():
            price = self.get_token_price(token, chain)
            if price > 0:
                prices[chain] = price
        
        return prices
    
    def find_arbitrage(self, token: str, amount_usd: float = 1000) -> dict:
        """
        Find cross-chain arbitrage opportunity for a token.
        """
        prices = self.get_all_chain_prices(token)
        
        if len(prices) < 2:
            return {'opportunity': False, 'reason': 'Token not found on multiple chains'}
        
        # Find best buy and sell chains
        buy_chain = min(prices, key=prices.get)
        sell_chain = max(prices, key=prices.get)
        
        buy_price = prices[buy_chain]
        sell_price = prices[sell_chain]
        
        # Calculate spread
        spread_pct = (sell_price - buy_price) / buy_price * 100
        
        # Calculate costs
        buy_gas = self.chains[buy_chain]['avg_gas_usd']
        sell_gas = self.chains[sell_chain]['avg_gas_usd']
        bridge_cost = self.bridge_costs.get((buy_chain, sell_chain), 
                      self.bridge_costs.get((sell_chain, buy_chain), 15))
        
        total_cost = buy_gas + sell_gas + bridge_cost
        
        # Calculate profit
        gross_profit = amount_usd * (spread_pct / 100)
        net_profit = gross_profit - total_cost
        
        opportunity = net_profit > self.min_profit_usd
        
        return {
            'opportunity': opportunity,
            'token': token,
            'buy_chain': buy_chain,
            'sell_chain': sell_chain,
            'buy_price': round(buy_price, 6),
            'sell_price': round(sell_price, 6),
            'spread_pct': round(spread_pct, 2),
            'gross_profit': round(gross_profit, 2),
            'total_cost': round(total_cost, 2),
            'net_profit': round(net_profit, 2),
            'roi_pct': round(net_profit / amount_usd * 100, 2) if amount_usd > 0 else 0
        }
    
    def scan_opportunities(self, tokens: list = None) -> list:
        """
        Scan multiple tokens for arbitrage opportunities.
        """
        tokens = tokens or ['USDC', 'USDT', 'ETH', 'WBTC', 'LINK', 'UNI', 'AAVE']
        
        opportunities = []
        
        for token in tokens:
            result = self.find_arbitrage(token)
            if result.get('opportunity'):
                opportunities.append(result)
        
        # Sort by net profit
        opportunities.sort(key=lambda x: x.get('net_profit', 0), reverse=True)
        
        return opportunities
    
    def monitor_stablecoin_depegs(self) -> list:
        """
        Monitor stablecoins for depeg arbitrage opportunities.
        """
        stables = ['USDC', 'USDT', 'DAI', 'BUSD']
        depegs = []
        
        for stable in stables:
            prices = self.get_all_chain_prices(stable)
            
            for chain, price in prices.items():
                if abs(price - 1.0) > 0.005:  # More than 0.5% off peg
                    depegs.append({
                        'symbol': stable,
                        'chain': chain,
                        'price': price,
                        'deviation_pct': round((price - 1.0) * 100, 3),
                        'direction': 'ABOVE' if price > 1 else 'BELOW'
                    })
        
        return depegs
    
    def get_bridge_status(self, from_chain: str, to_chain: str) -> dict:
        """
        Check bridge status and estimated time.
        """
        # In production, query actual bridge APIs
        return {
            'from': from_chain,
            'to': to_chain,
            'status': 'OPERATIONAL',
            'estimated_time': '10-30 minutes',
            'cost_usd': self.bridge_costs.get((from_chain, to_chain), 15)
        }
    
    def calculate_optimal_route(self, token: str, amount_usd: float, 
                                 from_chain: str, to_chain: str) -> dict:
        """
        Find optimal bridging route considering costs and time.
        """
        direct_cost = self.bridge_costs.get((from_chain, to_chain))
        
        if direct_cost:
            return {
                'route': [from_chain, to_chain],
                'cost': direct_cost,
                'is_direct': True
            }
        
        # Find cheapest 2-hop route
        best_route = None
        best_cost = float('inf')
        
        for mid_chain in self.chains.keys():
            if mid_chain in [from_chain, to_chain]:
                continue
            
            cost1 = self.bridge_costs.get((from_chain, mid_chain), 
                   self.bridge_costs.get((mid_chain, from_chain)))
            cost2 = self.bridge_costs.get((mid_chain, to_chain),
                   self.bridge_costs.get((to_chain, mid_chain)))
            
            if cost1 and cost2:
                total = cost1 + cost2
                if total < best_cost:
                    best_cost = total
                    best_route = [from_chain, mid_chain, to_chain]
        
        return {
            'route': best_route or [from_chain, to_chain],
            'cost': best_cost if best_cost < float('inf') else 20,
            'is_direct': False
        }
