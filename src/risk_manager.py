from src.config import STOP_LOSS_PCT, TAKE_PROFIT_PCT

class RiskManager:
    def __init__(self, exchange_manager, db_manager=None):
        self.exchange = exchange_manager
        self.db = db_manager

    def manage_orders(self, symbol, current_price):
        """
        Dynamic Trailing Stop Logic.
        1. Fetch open orders for symbol.
        2. Identify Stop Loss orders.
        3. Check if we are deep in profit -> Move SL to Break Even or Trail.
        """
        # This is a simplified implementation for Spot.
        # It assumes ANY open SELL STOP order is an SL for a long position.
        
        try:
            open_orders = self.exchange.exchange.fetch_open_orders(symbol)
            
            for order in open_orders:
                # We are looking for SELL orders (since we Long spot)
                if order['side'] != 'sell':
                    continue
                    
                # Check for Stop Loss type orders
                if order['type'] in ['stop_loss', 'stop_loss_limit', 'STOP_LOSS', 'STOP_LOSS_LIMIT']:
                    stop_price = float(order['stopPrice'])
                    amount = float(order['amount'])
                    
                    # Logic: 
                    # If Price > StopPrice + (2 * Risk), move StopPrice UP.
                    # Or simpler: Trail by fixed %.
                    
                    entry_price = 0
                    if self.db:
                        active_trades = self.db.get_active_trades()
                        for t in active_trades:
                            if t['symbol'] == symbol:
                                entry_price = float(t['entry_price'])
                                break
                    
                    # Default: Maintain standard Stop Loss distance
                    current_buffer = STOP_LOSS_PCT
                    
                    # SMART TRAILING: Tighten stop as profit increases
                    if entry_price > 0:
                        profit_pct = (current_price - entry_price) / entry_price
                        
                        # 1. Beakeven Lock (at 1.0% profit)
                        if profit_pct > 0.010:
                            min_sl = entry_price * 1.002 # Entry + 0.2% (Fees)
                            # Tighten trail to 1.0%
                            current_buffer = min(current_buffer, 0.010)
                            
                        # 2. Profit Protect (at 2.0% profit)
                        if profit_pct > 0.020:
                            min_sl = entry_price * 1.010 # Secure 1% profit
                            current_buffer = min(current_buffer, 0.005) # 0.5% trail
                            
                        # 3. Runners (at 5.0% profit)
                        if profit_pct > 0.050:
                            current_buffer = min(current_buffer, 0.002) # Super tight 0.2% trail

                    target_sl = current_price * (1 - current_buffer)
                    
                    # Enforce Breakeven locks if applicable
                    if entry_price > 0 and profit_pct > 0.010:
                        target_sl = max(target_sl, min_sl)
                    
                    # Only move SL UP. Never down.
                    # And only move it if the difference is significant (to avoid spamming API)
                    if target_sl > stop_price * 1.002: # 0.2% improvement (reduced from 1%)
                        print(f"[RiskManager] Smart Trail {symbol}: Profit {profit_pct:.1%}. Moving SL {stop_price} -> {target_sl} (Buffer {current_buffer:.1%})")
                        
                        # Cancel Old
                        self.exchange.exchange.cancel_order(order['id'], symbol)
                        
                        # Place New
                        self.exchange.exchange.create_order(symbol, 'stop_loss_limit', 'sell', amount, target_sl, params={'stopPrice': target_sl})
                        
        except Exception as e:
            print(f"Error managing risk for {symbol}: {e}")
