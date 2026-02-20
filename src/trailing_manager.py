"""
Trailing Stop and Take-Profit Manager - ULTIMATE EDITION
3-Stage Smart Trailing + Partial Profit Taking + Time-Based Exits
"""
from datetime import datetime
from src.database_manager import DatabaseManager
from src.exchange_manager import ExchangeManager


class TrailingManager:
    """
    Advanced trailing stop manager with 3-stage profit locking.
    
    Stage 1: Lock breakeven at +1R
    Stage 2: Trail at 50% of gains after +2R
    Stage 3: Tighten trail to 30% after +3R
    """
    
    def __init__(self, exchange: ExchangeManager, db: DatabaseManager):
        self.exchange = exchange
        self.db = db
        
        # ============ FIX 38: MODE-ADAPTIVE TRAILING CONFIG ============
        # Load trailing parameters based on active trading mode
        try:
            from src.config import ACTIVE_MODE
            mode_trailing = {
                'Ultra Scalping': {'s1': 0.005, 's2': 0.01, 's3': 0.02, 'partial': 0.008, 'stale_h': 4},
                'Scalping':       {'s1': 0.008, 's2': 0.015, 's3': 0.03, 'partial': 0.012, 'stale_h': 8},
                'Day Trading':    {'s1': 0.01,  's2': 0.02,  's3': 0.04, 'partial': 0.015, 'stale_h': 24},
                'Swing':          {'s1': 0.03,  's2': 0.06,  's3': 0.10, 'partial': 0.04,  'stale_h': 72},
                'Investing':      {'s1': 0.05,  's2': 0.10,  's3': 0.20, 'partial': 0.08,  'stale_h': 168},
            }
            mt = mode_trailing.get(ACTIVE_MODE, mode_trailing['Day Trading'])
        except Exception:
            mt = {'s1': 0.01, 's2': 0.02, 's3': 0.04, 'partial': 0.015, 'stale_h': 24}
        
        # Stage 1: Breakeven
        self.stage1_trigger = mt['s1']
        self.stage1_buffer = 0.002
        
        # Stage 2: Medium Trail
        self.stage2_trigger = mt['s2']
        self.stage2_trail_pct = 0.50
        
        # Stage 3: Tight Trail (maximize gains)
        self.stage3_trigger = mt['s3']
        self.stage3_trail_pct = 0.30
        
        # ============ 3-LEVEL PARTIAL PROFIT CONFIG ============
        from src.config import ENABLE_PARTIAL_TP
        self.partial_enabled = ENABLE_PARTIAL_TP
        self.tp1_trigger = mt['partial']       # e.g. 1.5% — sell 33%
        self.tp2_trigger = mt['partial'] * 2.5  # e.g. 3.75% — sell 33%
        self.tp1_pct = 0.33   # Sell 33% at TP1
        self.tp2_pct = 0.33   # Sell 33% at TP2
        # Remaining 34% rides with trailing stop
        
        # ============ TIME-BASED EXIT CONFIG ============
        self.time_exit_enabled = True
        self.max_hold_candles = 20
        self.stale_trade_hours = mt['stale_h']
        
        # Track peak prices for each trade
        self.peak_prices = {}
        self.partial_level = {}  # trade_id -> highest TP level reached (0, 1, or 2)
        
        print(f"[TRAIL] Mode-adaptive trailing: Stage1={self.stage1_trigger:.1%} Stage2={self.stage2_trigger:.1%} Stage3={self.stage3_trigger:.1%} | TP1={self.tp1_trigger:.1%} TP2={self.tp2_trigger:.1%} Stale={self.stale_trade_hours}h")
    
    def update_trailing_stops(self, symbol: str, current_price: float):
        """
        3-STAGE SMART TRAILING SYSTEM
        
        1. Breakeven Lock: Secures entry after +1%
        2. Medium Trail: Follows 50% of profit after +2%
        3. Tight Trail: Locks 70% of profit after +4%
        """
        open_trades = [t for t in self.db.get_all_trades() 
                       if t['status'] == 'OPEN' and t['symbol'] == symbol]
        
        if not open_trades:
            return
        
        for trade in open_trades:
            trade_id = trade['id']
            entry_price = trade['entry_price']
            trade_type = trade.get('type', 'BUY')
            
            if trade_type != 'BUY':
                continue  # Only handle longs for spot
            
            # Update peak price tracking
            if trade_id not in self.peak_prices:
                self.peak_prices[trade_id] = entry_price
            if current_price > self.peak_prices[trade_id]:
                self.peak_prices[trade_id] = current_price
            
            peak_price = self.peak_prices[trade_id]
            
            # Calculate profits
            profit_from_entry = (current_price - entry_price) / entry_price
            profit_from_peak = (peak_price - entry_price) / entry_price
            
            # Get current SL
            current_sl = trade.get('stop_loss', entry_price * 0.97)
            new_sl = current_sl
            stage = 0
            action = None
            
            # ========== STAGE 3: Tight Trail (+4%) ==========
            if profit_from_peak >= self.stage3_trigger:
                stage = 3
                # Lock 70% of peak profit (trail at 30%)
                locked_profit = profit_from_peak * (1 - self.stage3_trail_pct)
                new_sl = entry_price * (1 + locked_profit)
                action = f"Stage 3: Tight trail, locking {locked_profit:.1%} profit"
            
            # ========== STAGE 2: Medium Trail (+2%) ==========
            elif profit_from_peak >= self.stage2_trigger:
                stage = 2
                # Lock 50% of peak profit
                locked_profit = profit_from_peak * (1 - self.stage2_trail_pct)
                new_sl = entry_price * (1 + locked_profit)
                action = f"Stage 2: Medium trail, locking {locked_profit:.1%} profit"
            
            # ========== STAGE 1: Breakeven (+1%) ==========
            elif profit_from_entry >= self.stage1_trigger:
                stage = 1
                
                # ============ FIX 55: REGIME-ADAPTIVE BREAKEVEN BUFFER ============
                # Wider buffer for BULLISH trends (0.5%) to avoid noise stop-outs
                # Standard buffer (0.3%) for RANGING/others
                regime = trade.get('_regime_at_entry', 'RANGING')
                be_buffer = 0.005 if regime == 'BULLISH' else 0.003
                
                # ============ FIX 56: ATR-BASED TRAILING (PROXY FOR S/R) ============
                # If we have ATR data, use it for smarter clearance
                atr = float(trade.get('_atr_value', 0))
                if atr > 0:
                    # Trail by 1 ATR instead of fixed %
                    be_buffer_price = atr * 1.0
                    breakeven_sl = entry_price + be_buffer_price
                    action = f"Stage 1: Breakeven (ATR-based) locked at ${breakeven_sl:.4f}"
                else:
                    breakeven_sl = entry_price * (1 + be_buffer)
                    action = f"Stage 1: Breakeven ({be_buffer:.1%}) locked at ${breakeven_sl:.4f}"

                if current_sl < breakeven_sl:
                    new_sl = breakeven_sl
            
            # Only move SL UP, never down
            if new_sl > current_sl:
                self._update_stop_loss(trade, new_sl)
                if action:
                    print(f"[\ud83d\udee1\ufe0f TRAIL S{stage}] {symbol}: {action}")
            
            # ========== 3-LEVEL PARTIAL PROFIT TAKING ==========
            if self.partial_enabled:
                current_level = self.partial_level.get(trade_id, 0)
                
                # TP2: Sell another 33% at 2.5× trigger
                if current_level == 1 and profit_from_entry >= self.tp2_trigger:
                    self._take_staged_profit(trade, current_price, level=2, sell_pct=self.tp2_pct)
                    self.partial_level[trade_id] = 2
                    # Trail SL to TP1 level
                    tp1_sl = entry_price * (1 + self.tp1_trigger)
                    if current_sl < tp1_sl:
                        self._update_stop_loss(trade, tp1_sl)
                        print(f"[🛡️ TP2 TRAIL] {symbol}: SL raised to TP1 level ${tp1_sl:.4f}")
                
                # TP1: Sell 33% at trigger
                elif current_level == 0 and profit_from_entry >= self.tp1_trigger:
                    self._take_staged_profit(trade, current_price, level=1, sell_pct=self.tp1_pct)
                    self.partial_level[trade_id] = 1
                    # Move SL to breakeven
                    be_price = entry_price * 1.002  # Tiny buffer above entry
                    if current_sl < be_price:
                        self._update_stop_loss(trade, be_price)
                        print(f"[🛡️ TP1 BE] {symbol}: SL moved to breakeven ${be_price:.4f}")
    
    def _take_staged_profit(self, trade: dict, current_price: float, level: int, sell_pct: float):
        """
        Take staged partial profit at TP1 or TP2.
        Level 1: Sell 33% at TP1
        Level 2: Sell 33% at TP2
        Remaining 34% rides with trailing stop (TP3)
        """
        trade_id = trade['id']
        symbol = trade['symbol']
        amount = trade.get('amount', 0)
        entry_price = trade['entry_price']
        
        partial_amount = amount * sell_pct
        profit_pct = (current_price - entry_price) / entry_price
        
        tp_label = f"TP{level}"
        print(f"[💰 {tp_label}] {symbol}: Selling {sell_pct:.0%} at +{profit_pct:.1%}")
        
        from src.config import DRY_RUN_MODE
        if DRY_RUN_MODE:
            partial_pnl = (current_price - entry_price) * partial_amount
            print(f"[💰 {tp_label}] (Paper) Sold {partial_amount:.6f} @ ${current_price:.4f} | Locked: ${partial_pnl:.2f}")
            try:
                from src.runtime_settings import get_setting, update_setting
                current_balance = float(get_setting('paper_balance', 10000))
                new_balance = current_balance + partial_pnl
                update_setting('paper_balance', str(new_balance))
                print(f"[💰 {tp_label}] Paper balance: ${current_balance:.2f} → ${new_balance:.2f}")
            except Exception:
                pass
        elif partial_amount > 0:
            try:
                order = self.exchange.exchange.create_market_sell_order(
                    symbol=symbol,
                    amount=partial_amount
                )
                partial_pnl = (current_price - entry_price) * partial_amount
                print(f"[💰 {tp_label}] Sold {partial_amount} @ ${current_price:.4f} | Locked: ${partial_pnl:.2f}")
            except Exception as e:
                print(f"[{tp_label}] Error taking partial: {e}")
    
    def _update_stop_loss(self, trade: dict, new_sl: float):
        """
        Update stop loss for a trade.
        """
        trade_id = trade['id']
        symbol = trade['symbol']
        amount = trade.get('amount', 0)
        
        from src.config import DRY_RUN_MODE
        if not DRY_RUN_MODE and amount > 0:
            try:
                # Cancel existing stop order if tracked
                old_order_id = trade.get('stop_order_id')
                if old_order_id:
                    try:
                        self.exchange.exchange.cancel_order(old_order_id, symbol)
                    except:
                        pass  # Order may already be filled/cancelled
                
                # Place new stop-limit order
                stop_order = self.exchange.exchange.create_order(
                    symbol=symbol,
                    type='stop_loss_limit',
                    side='sell',
                    amount=amount,
                    price=new_sl * 0.995,
                    params={'stopPrice': new_sl}
                )
                print(f"[TRAIL] New SL: ${new_sl:.4f} | Order: {stop_order.get('id')}")
                
            except Exception as e:
                print(f"[TRAIL] Error updating stop: {e}")
        else:
            print(f"[TRAIL] Dry run - SL would be ${new_sl:.4f}")
    
    def check_time_based_exit(self, symbol: str, current_price: float, 
                               timeframe_minutes: int = 60) -> list:
        """
        Exit stale trades based on time rules.
        
        Rules:
        1. Exit profitable trades after N candles
        2. Force exit any trade after 24h to free capital
        """
        open_trades = [t for t in self.db.get_all_trades() 
                       if t['status'] == 'OPEN' and t['symbol'] == symbol]
        
        exits = []
        max_hold_minutes = self.max_hold_candles * timeframe_minutes
        
        for trade in open_trades:
            entry_price = trade['entry_price']
            entry_time = datetime.fromisoformat(trade['entry_time'])
            age_minutes = (datetime.now() - entry_time).total_seconds() / 60
            age_hours = age_minutes / 60
            
            profit_pct = (current_price - entry_price) / entry_price
            
            should_exit = False
            reason = ""
            
            # Rule 1: Profitable trade held too long
            if age_minutes >= max_hold_minutes and profit_pct > 0.005:
                should_exit = True
                reason = f"Time exit: +{profit_pct:.1%} after {age_minutes:.0f}min"
            
            # Rule 2: Stale trade (free capital)
            elif age_hours >= self.stale_trade_hours:
                if profit_pct > -0.01:  # Not deeply in loss
                    should_exit = True
                    reason = f"Capital rotation after {age_hours:.0f}h (+{profit_pct:.1%})"
            
            if should_exit:
                exits.append({
                    'trade': trade,
                    'reason': reason,
                    'price': current_price,
                    'pnl_pct': profit_pct
                })
                print(f"[⏰ TIME EXIT] {symbol}: {reason}")
        
        return exits
    
    def check_momentum_exit(self, symbol: str, current_price: float, 
                            recent_low: float, atr: float) -> list:
        """
        Exit if momentum reverses (price drops X ATR from recent high).
        """
        open_trades = [t for t in self.db.get_all_trades() 
                       if t['status'] == 'OPEN' and t['symbol'] == symbol]
        
        exits = []
        
        for trade in open_trades:
            trade_id = trade['id']
            entry_price = trade['entry_price']
            
            if trade_id not in self.peak_prices:
                continue
            
            peak = self.peak_prices[trade_id]
            drop_from_peak = peak - current_price
            
            # If price drops 2 ATR from peak while in profit
            if drop_from_peak > 2 * atr and current_price > entry_price:
                profit_pct = (current_price - entry_price) / entry_price
                exits.append({
                    'trade': trade,
                    'reason': f"Momentum exit: dropped 2 ATR from peak (+{profit_pct:.1%})",
                    'price': current_price,
                    'pnl_pct': profit_pct
                })
        
        return exits
    
    def get_trailing_stats(self) -> dict:
        """Get trailing manager statistics."""
        trades = self.db.get_all_trades()
        closed = [t for t in trades if t['status'] == 'CLOSED']
        open_trades = [t for t in trades if t['status'] == 'OPEN']
        
        return {
            'open_positions': len(open_trades),
            'closed_trades': len(closed),
            'partial_exits_taken': len(self.partial_level),
            'peaks_tracked': len(self.peak_prices),
            'config': {
                'stage1_trigger': f"+{self.stage1_trigger:.0%}",
                'stage2_trigger': f"+{self.stage2_trigger:.0%}",
                'stage3_trigger': f"+{self.stage3_trigger:.0%}",
                'partial_at': f"+{self.partial_trigger:.1%}",
                'partial_size': f"{self.partial_size:.0%}"
            }
        }
    
    def reset_trade_state(self, trade_id: str):
        """Clean up state when trade closes."""
        if trade_id in self.peak_prices:
            del self.peak_prices[trade_id]
        if trade_id in self.partial_level:
            del self.partial_level[trade_id]
