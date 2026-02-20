import pandas as pd
import logging
from src.exchange_manager import ExchangeManager

logger = logging.getLogger(__name__)

class PortfolioManager:
    """
    Handles asset allocation and rebalancing logic.
    """
    def __init__(self, exchange_manager: ExchangeManager):
        self.exchange = exchange_manager

    def get_portfolio_state(self):
        """
        Fetches balances and calculates current weights.
        """
        balance = self.exchange.fetch_balance()
        if not balance:
            return None

        # Filter for assets we actually hold (and have value)
        holdings = []
        total_value_usdt = 0

        # The 'total' key in CCXT balance contains asset names -> total amounts
        totals = balance.get('total', {})
        
        for asset, amount in totals.items():
            if amount <= 0:
                continue

            if asset == 'USDT':
                price = 1.0
            else:
                try:
                    # Try to fetch price for ASSET/USDT
                    ticker = self.exchange.exchange.fetch_ticker(f"{asset}/USDT")
                    price = float(ticker['last'])
                except:
                    # If no USDT pair found, ignore or handle cross-rates (skipping for simplicity)
                    continue

            value_usdt = amount * price
            total_value_usdt += value_usdt
            holdings.append({
                'asset': asset,
                'amount': amount,
                'price': price,
                'value_usdt': value_usdt
            })

        # Calculate Weights
        for h in holdings:
            h['weight'] = (h['value_usdt'] / total_value_usdt) if total_value_usdt > 0 else 0

        return {
            'total_value_usdt': total_value_usdt,
            'holdings': holdings
        }

    def generate_rebalance_orders(self, target_weights: dict):
        """
        Compares current weights vs targets and suggests orders.
        target_weights: {'BTC': 0.4, 'ETH': 0.2, 'USDT': 0.4}
        """
        state = self.get_portfolio_state()
        if not state:
            return []

        total_value = state['total_value_usdt']
        current_holdings = {h['asset']: h for h in state['holdings']}
        
        orders = []
        
        # Iterate through all assets in targets + current holdings
        all_assets = set(list(target_weights.keys()) + list(current_holdings.keys()))
        
        for asset in all_assets:
            if asset == 'USDT': continue
            
            target_pct = target_weights.get(asset, 0)
            target_value = total_value * target_pct
            
            current_h = current_holdings.get(asset, {'value_usdt': 0, 'amount': 0, 'price': 0})
            current_value = current_h['value_usdt']
            
            diff_usdt = target_value - current_value
            
            # Use a threshold (e.g., $10 or 1% of total) to avoid tiny trades
            if abs(diff_usdt) < 10:
                continue
                
            price = current_h['price']
            if price == 0:
                # If we don't hold it, fetch the ticker
                try:
                    ticker = self.exchange.exchange.fetch_ticker(f"{asset}/USDT")
                    price = float(ticker['last'])
                except: continue

            amount = abs(diff_usdt) / price
            side = 'buy' if diff_usdt > 0 else 'sell'
            
            orders.append({
                'symbol': f"{asset}/USDT",
                'side': side,
                'amount': amount,
                'value_usdt': abs(diff_usdt)
            })

        return orders
