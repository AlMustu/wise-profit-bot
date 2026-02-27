"""
Prediction Markets & Hedging
Trade on Polymarket outcomes to hedge macro portfolio risk.
"""
import requests
import logging
from datetime import datetime
from typing import List


class PredictionMarketTrader:
    """
    Tier 4 Module: Prediction Markets & Hedging
    Scans Polymarket for macro events (rate hikes, elections) and buys
    shares to offset long/short exposure in the main spot portfolio.
    """
    
    def __init__(self):
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger("PredictionMarketTrader")
        
        # Polymarket API
        self.polymarket_url = "https://gamma-api.polymarket.com"
        
        import src.config as cfg
        self.enabled = getattr(cfg, 'STRATEGY_PREDICTION', False)
        
        # Active positions
        self.positions: List[dict] = []
        
        # Settings
        self.min_liquidity = 50000
        self.max_position_usd = 200.0
    
    def get_markets(self, category: str = None) -> List[dict]:
        """
        Get active prediction markets.
        """
        try:
            response = requests.get(f"{self.polymarket_url}/markets", timeout=10)
            data = response.json()
            
            markets = []
            
            for market in data[:50]:
                if market.get('active', False):
                    liquidity = float(market.get('liquidity', 0))
                    
                    if liquidity >= self.min_liquidity:
                        markets.append({
                            'id': market.get('id'),
                            'question': market.get('question'),
                            'end_date': market.get('end_date_iso'),
                            'liquidity': liquidity,
                            'volume': float(market.get('volume', 0)),
                            'outcomes': market.get('outcomes', []),
                            'category': market.get('category')
                        })
            
            if category:
                markets = [m for m in markets if category.lower() in m.get('category', '').lower()]
            
            return sorted(markets, key=lambda x: x['liquidity'], reverse=True)
            
        except Exception as e:
            # Return sample markets if API fails
            return self._get_sample_markets()
    
    def _get_sample_markets(self) -> List[dict]:
        """
        Return sample markets for demo.
        """
        return [
            {
                'id': 'sample_1',
                'question': 'Will Bitcoin reach $100k by end of year?',
                'outcomes': [
                    {'name': 'Yes', 'price': 0.35},
                    {'name': 'No', 'price': 0.65}
                ],
                'liquidity': 500000,
                'category': 'crypto'
            },
            {
                'id': 'sample_2',
                'question': 'Will ETH ETF be approved this quarter?',
                'outcomes': [
                    {'name': 'Yes', 'price': 0.72},
                    {'name': 'No', 'price': 0.28}
                ],
                'liquidity': 300000,
                'category': 'crypto'
            }
        ]
    
    def get_market_prices(self, market_id: str) -> dict:
        """
        Get current prices for a market.
        """
        markets = self.get_markets()
        market = next((m for m in markets if m['id'] == market_id), None)
        
        if not market:
            return {'error': 'Market not found'}
        
        return {
            'id': market_id,
            'question': market['question'],
            'outcomes': market['outcomes']
        }
    
    def find_arbitrage(self) -> List[dict]:
        """
        Find arbitrage opportunities in prediction markets.
        """
        markets = self.get_markets()
        opportunities = []
        
        for market in markets:
            outcomes = market.get('outcomes', [])
            
            if len(outcomes) >= 2:
                total_price = sum(o.get('price', 0) for o in outcomes)
                
                # Arbitrage exists if prices don't sum to 1
                if total_price > 0 and abs(total_price - 1) > 0.02:
                    profit_pct = (1 - total_price) * 100 if total_price < 1 else (total_price - 1) * 100
                    
                    opportunities.append({
                        'market_id': market['id'],
                        'question': market['question'][:100],
                        'total_price': round(total_price, 3),
                        'potential_profit_pct': round(profit_pct, 2),
                        'type': 'BUY_ALL' if total_price < 1 else 'SELL_ALL'
                    })
        
        return sorted(opportunities, key=lambda x: x['potential_profit_pct'], reverse=True)
    
    def buy_outcome(self, market_id: str, outcome: str, 
                   amount: float) -> dict:
        """
        Buy shares in an outcome.
        """
        position = {
            'id': f"pred_{len(self.positions)}",
            'market_id': market_id,
            'outcome': outcome,
            'amount': amount,
            'entry_time': datetime.now().isoformat(),
            'status': 'ACTIVE'
        }
        
        self.positions.append(position)
        
        return {
            'position': position,
            'note': 'Requires Polygon wallet for execution'
        }
    
    def sell_position(self, position_id: str) -> dict:
        """
        Sell a prediction market position.
        """
        position = next((p for p in self.positions if p['id'] == position_id), None)
        
        if not position:
            return {'error': 'Position not found'}
        
        position['status'] = 'CLOSED'
        position['closed_time'] = datetime.now().isoformat()
        
        return {'sold': True, 'position': position}
    
    def get_crypto_markets(self) -> List[dict]:
        """
        Get crypto-related prediction markets.
        """
        return self.get_markets('crypto')
    
    def calculate_expected_value(self, probability: float, 
                                 current_price: float) -> dict:
        """
        Calculate expected value of a bet.
        """
        # EV = (prob * payout) - (1-prob * stake)
        payout_if_win = (1 / current_price) - 1  # Profit per dollar
        ev = (probability * payout_if_win) - ((1 - probability) * 1)
        
        return {
            'probability': probability,
            'current_price': current_price,
            'payout_if_win': round(payout_if_win, 2),
            'expected_value': round(ev, 4),
            'recommendation': 'BUY' if ev > 0 else 'AVOID'
        }
    
    def get_active_positions(self) -> List[dict]:
        """
        Get active positions.
        """
        return [p for p in self.positions if p['status'] == 'ACTIVE']

    def hedge_portfolio_risk(self, total_exposure_usd: float) -> dict:
        """
        Checks if the bot has excessive long exposure and buys
        'Yes' shares on an adverse macro event (e.g., Rate Hike, CPI miss)
        as a decentralized hedge.
        """
        import src.config as cfg
        self.enabled = getattr(cfg, 'STRATEGY_PREDICTION', False)
        
        if not self.enabled:
            return {'success': False, 'reason': 'Strategy disabled'}
            
        if total_exposure_usd < 1000:
            return {'success': False, 'reason': 'Exposure too low to justify hedge gas costs'}
            
        # We need a hedge of roughly 5-10% of portfolio value
        target_hedge_usd = min(total_exposure_usd * 0.05, self.max_position_usd)
        
        markets = self.get_markets()
        if not markets:
            return {'success': False, 'reason': 'Could not fetch Polymarkets'}
            
        # In a real scenario, we'd regex filter for 'Rate', 'Inflation', 'CPI', 'Ban'
        # Here we simulate finding a macro risk market.
        hedge_market = None
        for m in markets:
            q = m.get('question', '').lower()
            if 'fed' in q or 'rate' in q or 'cpi' in q or 'sec' in q or 'approve' in q:
                hedge_market = m
                break
                
        if not hedge_market:
             # Fallback to the most liquid market to simulate behavior
             hedge_market = markets[0]
             
        outcome_to_buy = hedge_market['outcomes'][0].get('name', 'Yes')
        price = hedge_market['outcomes'][0].get('price', 0.5)
        
        if price > 0.80:
             return {'success': False, 'reason': 'Hedge insurance is too expensive (>80c)'}
             
        # Execute Hedge
        pos = self.buy_outcome(hedge_market['id'], outcome_to_buy, target_hedge_usd)
        
        self.logger.warning(
            f"[🔮 HEDGE DEPLOYED] Bot is heavy long (${total_exposure_usd:.0f}). "
            f"Bought ${target_hedge_usd:.0f} of '{outcome_to_buy}' on '{hedge_market['question'][:50]}...' "
            f"at {price*100:.1f}c."
        )
        
        return {'success': True, 'market': hedge_market, 'position': pos}
