"""
NFT Floor Arbitrage
Find NFT price opportunities.
"""
import requests
from datetime import datetime
from typing import List


class NFTArbitrage:
    """
    NFT floor price arbitrage detection.
    Features:
    - Floor price monitoring
    - Cross-marketplace arbitrage
    - Undervalued detection
    """
    
    def __init__(self):
        # NFT APIs (would need API keys)
        self.marketplaces = {
            'opensea': 'https://api.opensea.io/api/v1',
            'blur': 'https://api.blur.io',
            'magic_eden': 'https://api-mainnet.magiceden.dev/v2'
        }
        
        # Watched collections
        self.watchlist: List[dict] = []
        
        # Opportunities found
        self.opportunities: List[dict] = []
    
    def get_collection_floor(self, collection: str, 
                            marketplace: str = 'opensea') -> dict:
        """
        Get floor price for a collection.
        """
        try:
            if marketplace == 'opensea':
                url = f"{self.marketplaces['opensea']}/collection/{collection}/stats"
                response = requests.get(url, timeout=10)
                data = response.json()
                
                stats = data.get('stats', {})
                
                return {
                    'collection': collection,
                    'floor_price': stats.get('floor_price'),
                    'total_volume': stats.get('total_volume'),
                    'num_owners': stats.get('num_owners'),
                    'total_supply': stats.get('total_supply'),
                    'marketplace': marketplace
                }
            
            return {'error': 'Marketplace not supported'}
            
        except Exception as e:
            return {
                'collection': collection,
                'error': str(e)
            }
    
    def compare_floors(self, collection: str) -> dict:
        """
        Compare floor prices across marketplaces.
        """
        # Get floor from each marketplace
        floors = {}
        
        for mp in ['opensea']:  # Would add more marketplaces
            result = self.get_collection_floor(collection, mp)
            if 'floor_price' in result and result['floor_price']:
                floors[mp] = result['floor_price']
        
        if len(floors) < 2:
            return {'arbitrage': False, 'reason': 'Not enough price data'}
        
        min_mp = min(floors, key=floors.get)
        max_mp = max(floors, key=floors.get)
        
        spread = floors[max_mp] - floors[min_mp]
        spread_pct = spread / floors[min_mp] * 100 if floors[min_mp] > 0 else 0
        
        if spread_pct > 5:  # >5% spread
            return {
                'arbitrage': True,
                'collection': collection,
                'buy_on': min_mp,
                'buy_price': floors[min_mp],
                'sell_on': max_mp,
                'sell_price': floors[max_mp],
                'spread_pct': round(spread_pct, 2)
            }
        
        return {'arbitrage': False, 'spread_pct': round(spread_pct, 2)}
    
    def find_undervalued(self, collections: List[str] = None) -> List[dict]:
        """
        Find undervalued NFTs within collections.
        """
        collections = collections or [
            'boredapeyachtclub',
            'mutant-ape-yacht-club',
            'azuki',
            'degods'
        ]
        
        undervalued = []
        
        for collection in collections:
            floor = self.get_collection_floor(collection)
            
            if 'error' in floor:
                continue
            
            # This would require listing data to find below-floor
            # Simplified version just tracks floors
            undervalued.append({
                'collection': collection,
                'floor': floor.get('floor_price'),
                'check': 'Look for listings <95% of floor'
            })
        
        return undervalued
    
    def add_to_watchlist(self, collection: str, alert_below: float = None):
        """
        Add collection to watchlist.
        """
        self.watchlist.append({
            'collection': collection,
            'alert_below': alert_below,
            'added': datetime.now().isoformat()
        })
    
    def check_watchlist(self) -> List[dict]:
        """
        Check watchlist for opportunities.
        """
        alerts = []
        
        for item in self.watchlist:
            floor = self.get_collection_floor(item['collection'])
            
            if 'floor_price' in floor and floor['floor_price']:
                current = floor['floor_price']
                
                if item.get('alert_below') and current <= item['alert_below']:
                    alerts.append({
                        'collection': item['collection'],
                        'current_floor': current,
                        'alert_price': item['alert_below'],
                        'action': 'BUY_OPPORTUNITY'
                    })
        
        return alerts
    
    def get_trending_collections(self) -> List[dict]:
        """
        Get trending NFT collections.
        """
        # Curated list for demo
        trending = [
            {'name': 'Bored Ape Yacht Club', 'slug': 'boredapeyachtclub'},
            {'name': 'Azuki', 'slug': 'azuki'},
            {'name': 'Pudgy Penguins', 'slug': 'pudgypenguins'},
            {'name': 'Doodles', 'slug': 'doodles-official'},
            {'name': 'CloneX', 'slug': 'clonex'}
        ]
        
        for collection in trending:
            floor = self.get_collection_floor(collection['slug'])
            collection['floor'] = floor.get('floor_price')
        
        return trending
    
    def calculate_rarity_value(self, rarity_rank: int, 
                               total_supply: int,
                               floor_price: float) -> dict:
        """
        Estimate value based on rarity.
        """
        # Rarity multiplier (higher rank = more common = lower multiplier)
        rarity_pct = rarity_rank / total_supply
        
        if rarity_pct <= 0.01:  # Top 1%
            multiplier = 3.0
        elif rarity_pct <= 0.05:  # Top 5%
            multiplier = 2.0
        elif rarity_pct <= 0.10:  # Top 10%
            multiplier = 1.5
        elif rarity_pct <= 0.25:  # Top 25%
            multiplier = 1.2
        else:
            multiplier = 1.0
        
        estimated_value = floor_price * multiplier
        
        return {
            'rarity_rank': rarity_rank,
            'rarity_percentile': round(rarity_pct * 100, 2),
            'floor_price': floor_price,
            'multiplier': multiplier,
            'estimated_value': round(estimated_value, 4)
        }
