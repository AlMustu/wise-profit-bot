"""
Paper Trading Exit Simulator
Simulates Stop-Loss and Take-Profit triggers for DRY_RUN mode.
"""
from datetime import datetime


class PaperExitSimulator:
    """
    Monitors open trades and simulates SL/TP triggers based on live market prices.
    Only active in DRY_RUN (Paper Trading) mode.
    """
    
    def __init__(self, db, exchange_mgr, notifier=None):
        """
        Args:
            db: DatabaseManager instance
            exchange_mgr: ExchangeManager instance for fetching prices
            notifier: Optional TelegramNotifier for alerts
        """
        self.db = db
        self.exchange = exchange_mgr
        self.notifier = notifier
        self.checked_symbols = set()  # Track symbols checked this cycle
    
    def check_exits(self):
        """
        Main method: Check all open trades for SL/TP triggers.
        Should be called once per main loop iteration.
        
        Returns:
            list: Trades that were closed this cycle
        """
        closed_trades = []
        open_trades = self._get_open_trades_with_sltp()
        
        if not open_trades:
            return closed_trades
        
        # Group by symbol to minimize API calls
        symbols = set(t['symbol'] for t in open_trades)
        price_cache = {}
        
        for symbol in symbols:
            try:
                price = self.exchange.get_market_price(symbol)
                if price and price > 0:
                    price_cache[symbol] = price
            except Exception as e:
                print(f"[PAPER SIM] Error fetching price for {symbol}: {e}")
        
        # Check each trade
        for trade in open_trades:
            symbol = trade['symbol']
            current_price = price_cache.get(symbol)
            
            if current_price is None:
                continue
            
            sl = trade.get('stop_loss')
            tp = trade.get('take_profit')
            entry = trade['entry_price']
            trade_type = trade.get('type', 'BUY')
            
            triggered = None
            exit_price = None
            
            # For LONG (BUY) trades:
            # - SL triggers when price drops BELOW stop_loss
            # - TP triggers when price rises ABOVE take_profit
            if trade_type == 'BUY':
                if sl and current_price <= sl:
                    triggered = 'STOP_LOSS'
                    # ============ FIX 48: PAPER SLIPPAGE SIMULATION ============
                    # SL fills are worse in reality (-0.1% slippage on avg)
                    exit_price = sl * 0.999
                elif tp and current_price >= tp:
                    triggered = 'TAKE_PROFIT'
                    # TP fills have minor slippage (-0.05%)
                    exit_price = tp * 0.9995
            # For SHORT (SELL) trades:
            # - SL triggers when price rises ABOVE stop_loss
            # - TP triggers when price drops BELOW take_profit
            elif trade_type == 'SELL':
                if sl and current_price >= sl:
                    triggered = 'STOP_LOSS'
                    exit_price = sl * 1.001  # Slippage goes against us
                elif tp and current_price <= tp:
                    triggered = 'TAKE_PROFIT'
                    exit_price = tp * 1.0005
            
            if triggered:
                self._close_trade(trade, exit_price, triggered)
                closed_trades.append({
                    'trade': trade,
                    'exit_price': exit_price,
                    'trigger': triggered
                })
        
        return closed_trades
    
    def _get_open_trades_with_sltp(self):
        """
        Fetches open trades that have SL/TP defined.
        """
        all_trades = self.db.get_all_trades() or []
        return [
            t for t in all_trades 
            if t.get('status') == 'OPEN' 
            and (t.get('stop_loss') or t.get('take_profit'))
        ]
    
    def _close_trade(self, trade, exit_price, trigger_type):
        """
        Marks a trade as closed in the database and calculates PnL.
        """
        trade_id = trade['id']
        entry_price = trade['entry_price']
        amount = trade['amount']
        symbol = trade['symbol']
        trade_type = trade.get('type', 'BUY')
        
        # Calculate PnL
        if trade_type == 'BUY':
            pnl = (exit_price - entry_price) * amount
            pnl_pct = ((exit_price - entry_price) / entry_price) * 100
        else:  # SELL/SHORT
            pnl = (entry_price - exit_price) * amount
            pnl_pct = ((entry_price - exit_price) / entry_price) * 100
        
        # Update database
        self.db.log_trade_exit(trade_id, exit_price, pnl, fee=0)
        
        # Console output
        emoji = "✅" if pnl > 0 else "❌"
        print(f"[PAPER SIM] {emoji} Trade #{trade_id} {symbol} closed by {trigger_type}")
        print(f"            Entry: ${entry_price:.6f} → Exit: ${exit_price:.6f} | PnL: ${pnl:.2f} ({pnl_pct:.2f}%)")
        
        # Telegram notification
        if self.notifier:
            try:
                self.notifier.notify_trade_exit(symbol, exit_price, pnl, pnl_pct)
            except Exception as e:
                print(f"[PAPER SIM] Notification error: {e}")
        
        return pnl
