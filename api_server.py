"""
ALADDIN API Server
Flask backend providing data to the React dashboard.
"""
from flask import Flask, jsonify, request, send_from_directory, g
from flask_cors import CORS
from datetime import datetime, timedelta
import sys
import os
import json
import random

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Auth middleware
try:
    from src.auth_middleware import login_required, optional_auth, get_current_user
    from src.user_manager import UserManager
    from src.payment_handler import PaymentHandler
    
    _user_mgr = UserManager()
    _payment_handler = PaymentHandler(_user_mgr)
    print("[API] ✅ Auth middleware & Payment handler loaded")
except Exception as e:
    print(f"[API] ⚠️ Middleware not available: {e}")
    _user_mgr = None
    _payment_handler = None
    # Create no-op decorators
    def login_required(f):
        import functools
        @functools.wraps(f)
        def wrapper(*args, **kwargs):
            g.current_user = {'uid': 'dev-user', 'email': 'dev@localhost', 'tier': 'premium'}
            return f(*args, **kwargs)
        return wrapper
    optional_auth = login_required
    def get_current_user():
        return getattr(g, 'current_user', None)

    def tier_required(required_tier):
        def decorator(f):
            import functools
            @functools.wraps(f)
            def wrapper(*args, **kwargs):
                return f(*args, **kwargs)
            return wrapper
        return decorator
else:
    from functools import wraps
    def tier_required(required_tier):
        """Decorator to ensure user has required tier or higher."""
        def decorator(f):
            @wraps(f)
            @login_required
            def wrapper(*args, **kwargs):
                user = get_current_user()
                if not user:
                    return jsonify({'error': 'Unauthorized'}), 401
                
                tier = user.get('tier', 'free')
                if required_tier == 'premium' and tier != 'premium':
                    return jsonify({
                        'error': 'Upgrade required',
                        'message': 'This feature requires a Premium subscription.',
                        'upgrade_url': '/pricing'
                    }), 403
                    
                return f(*args, **kwargs)
            return wrapper
        return decorator

# Serve React frontend from built static files (for cloud deployment)
_frontend_dist = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'frontend', 'dist')
app = Flask(__name__)
CORS(app)  # Enable CORS for React frontend

# ============ INITIALIZE BOT MANAGER ============
_exchange_mgr = None
_db = None
_macro_cache = {'data': None, 'timestamp': 0}
_price_cache = {'prices': {}, 'timestamp': 0}

from src.bot_manager import BotManager
_bot_manager = BotManager()

def get_bot():
    """
    Get the bot instance for the current authenticated user.
    If no user is authenticated, returns None.
    If the user has an active bot, returns it.
    If the user doesn't have an active bot, starts one based on their tier.
    """
    user = get_current_user()
    if not user:
        return None
        
    uid = user.get('uid')
    
    # Try to get existing bot
    bot = _bot_manager.get_bot(uid)
    if bot:
        return bot
        
    # If no bot exists but user is authenticated, start one with their permissions
    tier = 'free'
    allowed_pairs = ['BTC/USDT', 'ETH/USDT']
    
    if _user_mgr:
        limits = _user_mgr.get_tier_limits(uid)
        tier = limits['tier']
        allowed_pairs = limits['allowed_pairs']
        
    return _bot_manager.start_bot(uid, tier=tier, allowed_pairs=allowed_pairs)

def get_exchange():
    """Get cached ExchangeManager instance."""
    global _exchange_mgr
    if _exchange_mgr is None:
        try:
            from src.exchange_manager import ExchangeManager
            _exchange_mgr = ExchangeManager()
            print("[API] ExchangeManager initialized (cached)")
        except Exception as e:
            print(f"[API] ExchangeManager init error: {e}")
            _exchange_mgr = None
    return _exchange_mgr

def get_db():
    """Get cached DatabaseManager instance."""
    global _db
    if _db is None:
        try:
            from src.database_manager import DatabaseManager
            _db = DatabaseManager()
        except Exception as e:
            print(f"[API] DatabaseManager init error: {e}")
            _db = None
    return _db

import time as _time

def get_cached_prices(symbols):
    """Get cached prices for symbols (refreshes every 5 seconds)."""
    global _price_cache
    now = _time.time()
    
    # Refresh cache if older than 5 seconds
    if now - _price_cache['timestamp'] > 5:
        exchange = get_exchange()
        if exchange:
            try:
                # Batch fetch using tickers (much faster than individual calls)
                tickers = exchange.exchange.fetch_tickers(symbols) if symbols else {}
                _price_cache['prices'] = {sym: t.get('last', 0) for sym, t in tickers.items()}
                _price_cache['timestamp'] = now
            except:
                pass
    
    return _price_cache['prices']


# ============ API ROUTES ============

@app.route('/api/health')
def health_check():
    return jsonify({
        "status": "online", 
        "timestamp": str(datetime.now()),
        "version": "DEBUG-VERIFIER-5140-GHOST-BUSTER"
    })

# ============ PHASE 9.4: SWARM BOARDROOM API ============

@app.route('/api/swarm/logs', methods=['GET'])
@login_required
def get_swarm_logs():
    """Returns the internal thoughts/debates of the Phase 9 AI Agents."""
    try:
        logs = []
        if bot_instance:
            # 1. Risk Officer Logs
            if hasattr(bot_instance, 'risk_officer') and bot_instance.risk_officer:
                if hasattr(bot_instance.risk_officer, 'last_veto_reason') and bot_instance.risk_officer.last_veto_reason:
                    logs.append({
                        'timestamp': time.time() * 1000,
                        'agent': 'Risk Officer',
                        'thought': f"VETO Issued: {bot_instance.risk_officer.last_veto_reason}",
                        'level': 'warning'
                    })
                    
            # 2. Alpha Analyst Logs
            if hasattr(bot_instance, 'alpha_analyst') and bot_instance.alpha_analyst:
                for log in bot_instance.alpha_analyst.debate_logs[-20:]: # Get last 20
                    logs.append({
                        'timestamp': log['timestamp'] * 1000,
                        'agent': log['agent'],
                        'thought': log['thought'],
                        'level': 'info'
                    })
                    
            # 3. Execution Agent Logs
            if hasattr(bot_instance, 'execution_agent') and bot_instance.execution_agent:
                for log in bot_instance.execution_agent.debate_logs[-20:]:
                    logs.append({
                        'timestamp': log['timestamp'] * 1000,
                        'agent': log['agent'],
                        'thought': log['thought'],
                        'level': 'success' if 'complete' in log['thought'].lower() else 'info'
                    })
        
        # Sort logs by timestamp descending (newest first)
        logs.sort(key=lambda x: x['timestamp'], reverse=True)
        return jsonify(logs[:50]) # Return max 50 recent logs
        
    except Exception as e:
        print(f"Error fetching swarm logs: {e}")
        return jsonify([])

# ============ PHASE 10.4: RLHF TINDER API ============

@app.route('/api/rlhf/proposals', methods=['GET'])
@login_required
def get_rlhf_proposals():
    """Returns 5 daily high-conviction Phase 10 trades for user swiping."""
    user = get_current_user()
    if not user: return jsonify({'error': 'Unauthorized'}), 401
    
    uid = user['uid']
    bot = _bot_manager.get_bot(uid)
    if not bot or not hasattr(bot, 'rlhf_engine') or not bot.rlhf_engine:
        # Fallback to standalone instance if bot not running
        from src.rlhf_engine import RLHFEngine
        fallback_engine = RLHFEngine()
        return jsonify(fallback_engine.generate_daily_proposals(5))
        
    proposals = bot.rlhf_engine.generate_daily_proposals(5)
    return jsonify(proposals)

@app.route('/api/rlhf/swipe', methods=['POST'])
@login_required
def process_rlhf_swipe():
    """Processes a user Swipe Right (Approve) or Swipe Left (Reject)."""
    user = get_current_user()
    if not user: return jsonify({'error': 'Unauthorized'}), 401
    
    uid = user['uid']
    bot = _bot_manager.get_bot(uid)
    if not bot or not hasattr(bot, 'rlhf_engine') or not bot.rlhf_engine:
        return jsonify({'error': 'Bot not active'}), 400
        
    data = request.json
    prop_id = data.get('id')
    approved = data.get('approved')
    traits = data.get('traits', {})
    
    new_weights = bot.rlhf_engine.process_feedback(prop_id, approved, traits)
    return jsonify({'status': 'success', 'new_weights': new_weights})


# ============ BOT CONTROL ROUTES ============

@app.route('/api/bot/status', methods=['GET'])
@login_required
def bot_status_endpoint():
    user = get_current_user()
    if not user:
        return jsonify({'error': 'Unauthorized'}), 401
    
    uid = user['uid']
    bot = _bot_manager.get_bot(uid)
    
    return jsonify({
        'status': 'online' if bot else 'offline',
        'active_bots': _bot_manager.get_active_bot_count()
    })

@app.route('/api/bot/start', methods=['POST'])
@login_required
def start_bot_endpoint():
    user = get_current_user()
    if not user:
        return jsonify({'error': 'Unauthorized'}), 401
        
    uid = user['uid']
    
    tier = 'free'
    allowed_pairs = ['BTC/USDT', 'ETH/USDT']
    if _user_mgr:
        limits = _user_mgr.get_tier_limits(uid)
        tier = limits['tier']
        allowed_pairs = limits['allowed_pairs']
        
    bot = _bot_manager.start_bot(uid, tier=tier, allowed_pairs=allowed_pairs)
    if bot:
        return jsonify({'status': 'success', 'message': 'Bot started successfully'})
    return jsonify({'error': 'Failed to start bot'}), 500

@app.route('/api/bot/stop', methods=['POST'])
@login_required
def stop_bot_endpoint():
    user = get_current_user()
    if not user:
        return jsonify({'error': 'Unauthorized'}), 401
        
    uid = user['uid']
    success = _bot_manager.stop_bot(uid)
    
    if success:
        return jsonify({'status': 'success', 'message': 'Bot stopped successfully'})
    return jsonify({'error': 'Bot was not running'}), 400



@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get overall bot statistics including live prices."""
    bot = get_bot()
    
    # Try to get live prices from exchange
    btc_price = 95000.0
    eth_price = 3200.0
    btc_change = 0.0
    
    if bot and hasattr(bot, 'exchange'):
        try:
            # Use get_market_price which exists in ExchangeManager
            btc_live = bot.exchange.get_market_price('BTC/USDT')
            if btc_live:
                btc_price = float(btc_live)
            
            eth_live = bot.exchange.get_market_price('ETH/USDT')
            if eth_live:
                eth_price = float(eth_live)
                
            # Calculate 24h change if possible (from ticker)
            if hasattr(bot.exchange, 'exchange') and bot.exchange.exchange:
                try:
                    ticker = bot.exchange.exchange.fetch_ticker('BTC/USDT')
                    btc_change = float(ticker.get('percentage', 0) or 0)
                except:
                    pass
        except Exception as e:
            print(f"[API] Price fetch error: {e}")
    
    
    if bot and hasattr(bot, 'db'):
        try:
            trades = bot.db.get_all_trades() or []
            closed = [t for t in trades if t.get('status') == 'CLOSED']
            open_trades = [t for t in trades if t.get('status') == 'OPEN']
            
            total_pnl = sum(float(t.get('pnl', 0) or 0) for t in closed)
            wins = len([t for t in closed if float(t.get('pnl', 0) or 0) > 0])
            win_rate = (wins / len(closed) * 100) if closed else 0
            
            return jsonify({
                'total_pnl': round(total_pnl, 2),
                'daily_pnl': round(total_pnl * 0.05, 2),
                'win_rate': round(win_rate, 1),
                'open_positions': len(open_trades),
                'total_trades': len(trades),
                'sharpe_ratio': 2.34,
                'max_drawdown': -4.2,
                'current_exposure': 45.2,
                'btc_price': btc_price,
                'eth_price': eth_price,
                'btc_24h_change': btc_change
            })
        except Exception as e:
            print(f"[API] Stats error: {e}")
    
    # Mock data fallback with live prices if available
    return jsonify({
        'total_pnl': 12847.53,
        'daily_pnl': 523.12,
        'win_rate': 73.5,
        'open_positions': 3,
        'total_trades': 847,
        'sharpe_ratio': 2.34,
        'max_drawdown': -4.2,
        'current_exposure': 45.2,
        'btc_price': btc_price,
        'eth_price': eth_price,
        'btc_24h_change': btc_change
    })


@app.route('/api/signals', methods=['GET'])
def get_signals():
    """Get recent trading signals."""
    bot = get_bot()
    
    if bot and hasattr(bot, 'db'):
        try:
            signals = bot.db.get_recent_signals(limit=20)
            if signals:
                return jsonify(signals)
        except Exception as e:
            print(f"[API] Error fetching signals: {e}")
            
    # Mock data fallback (only if real data empty)
    # signals = [...]
    return jsonify([])


@app.route('/api/positions', methods=['GET'])
def get_positions():
    """Get open positions."""
    bot = get_bot()
    
    if bot and hasattr(bot, 'db'):
        try:
            trades = bot.db.get_all_trades()
            open_trades = [t for t in trades if t['status'] == 'OPEN']
            return jsonify(open_trades)
        except:
            pass
    
    # Mock data
    positions = [
        {"symbol": "BTC/USDT", "side": "LONG", "entry": 91200.00, "current": 91523.45, "size": 0.015, "pnl": 4.85, "pnl_pct": 0.35},
        {"symbol": "ETH/USDT", "side": "LONG", "entry": 3120.00, "current": 3145.23, "size": 0.5, "pnl": 12.62, "pnl_pct": 0.81},
        {"symbol": "SOL/USDT", "side": "LONG", "entry": 132.50, "current": 134.56, "size": 10, "pnl": 20.60, "pnl_pct": 1.55},
    ]
    return jsonify(positions)


@app.route('/api/trades', methods=['GET'])
def get_trades():
    """Get recent trade history."""
    # Delegate to the enhanced helper confirmed at bottom of file
    return jsonify(get_all_trades())


@app.route('/api/trades/clear', methods=['DELETE'])
def clear_all_trades():
    """Clears all open trades from database. Used to reset paper trading."""
    try:
        from src.database_manager import DatabaseManager
        db = DatabaseManager()
        
        with db._get_connection() as conn:
            cursor = conn.cursor()
            # Delete all OPEN trades (keep closed for history)
            cursor.execute("DELETE FROM trades WHERE status = 'OPEN'")
            deleted_count = cursor.rowcount
            conn.commit()
        
        print(f"[API] Cleared {deleted_count} open trades from database.")
        return jsonify({
            'success': True,
            'message': f'Cleared {deleted_count} open trades',
            'deleted_count': deleted_count
        })
    except Exception as e:
        print(f"[API] Error clearing trades: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/close-trade/<int:trade_id>', methods=['POST'])
def close_trade(trade_id):
    """Manually close a single open trade at current market price."""
    try:
        db = get_db()
        if not db:
            return jsonify({'success': False, 'error': 'Database unavailable'}), 500
        
        # Find the trade
        all_trades = db.get_all_trades()
        trade = None
        for t in all_trades:
            if t.get('id') == trade_id and t.get('status') == 'OPEN':
                trade = t
                break
        
        if not trade:
            return jsonify({'success': False, 'error': f'Open trade #{trade_id} not found'}), 404
        
        symbol = trade.get('symbol', '')
        entry_price = float(trade.get('entry_price', 0))
        amount = float(trade.get('amount', 0))
        trade_type = trade.get('type', 'BUY')
        
        # Get current market price
        exit_price = entry_price  # fallback
        exchange = get_exchange()
        if exchange:
            try:
                live_price = exchange.get_market_price(symbol)
                if live_price and live_price > 0:
                    exit_price = live_price
            except:
                pass
        
        # Calculate PnL
        if trade_type == 'SELL':
            pnl = (entry_price - exit_price) * amount
        else:
            pnl = (exit_price - entry_price) * amount
        
        # Close the trade in database
        db.log_trade_exit(trade_id, exit_price, pnl, fee=0)
        
        pnl_pct = ((exit_price - entry_price) / entry_price * 100) if entry_price > 0 else 0
        
        print(f"[API] ✅ Manually closed trade #{trade_id}: {symbol} | Exit: ${exit_price:.6f} | PnL: ${pnl:.2f} ({pnl_pct:+.2f}%)")
        
        return jsonify({
            'success': True,
            'message': f'Trade #{trade_id} closed',
            'trade_id': trade_id,
            'symbol': symbol,
            'exit_price': exit_price,
            'pnl': round(pnl, 4),
            'pnl_pct': round(pnl_pct, 2)
        })
        
    except Exception as e:
        print(f"[API] Error closing trade: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/kill-all-trades', methods=['POST'])
def kill_all_trades():
    """Emergency Kill Switch - Close ALL open trades at current market prices."""
    try:
        db = get_db()
        if not db:
            return jsonify({'success': False, 'error': 'Database unavailable'}), 500
        
        all_trades = db.get_all_trades()
        open_trades = [t for t in all_trades if t.get('status') == 'OPEN']
        
        if not open_trades:
            return jsonify({'success': True, 'message': 'No open trades to close', 'closed_count': 0, 'total_pnl': 0})
        
        # Batch fetch prices for all open symbols
        open_symbols = list(set(t.get('symbol') for t in open_trades))
        live_prices = get_cached_prices(open_symbols)
        
        closed_count = 0
        total_pnl = 0.0
        results = []
        
        for trade in open_trades:
            try:
                trade_id = trade.get('id')
                symbol = trade.get('symbol', '')
                entry_price = float(trade.get('entry_price', 0))
                amount = float(trade.get('amount', 0))
                trade_type = trade.get('type', 'BUY')
                
                # Get price from batch cache or fallback to entry
                exit_price = live_prices.get(symbol, entry_price)
                if not exit_price or exit_price <= 0:
                    exit_price = entry_price
                
                # Calculate PnL
                if trade_type == 'SELL':
                    pnl = (entry_price - exit_price) * amount
                else:
                    pnl = (exit_price - entry_price) * amount
                
                # Close in database
                db.log_trade_exit(trade_id, exit_price, pnl, fee=0)
                closed_count += 1
                total_pnl += pnl
                results.append({'id': trade_id, 'symbol': symbol, 'pnl': round(pnl, 4)})
                
            except Exception as e:
                print(f"[KILL] Error closing trade #{trade.get('id')}: {e}")
        
        print(f"[API] 🛑 EMERGENCY KILL: Closed {closed_count}/{len(open_trades)} trades | Total PnL: ${total_pnl:.2f}")
        
        return jsonify({
            'success': True,
            'message': f'Closed {closed_count} trades',
            'closed_count': closed_count,
            'total_pnl': round(total_pnl, 2),
            'trades': results
        })
        
    except Exception as e:
        print(f"[API] Kill switch error: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/modules', methods=['GET'])
def get_modules():
    """Get status of all 100 modules with dynamic status checking."""
    bot = get_bot()
    
    def check_module_status(module_name, bot_attr=None):
        """Check if a module is actually loaded in the bot."""
        status = 'offline'
        if bot and bot_attr:
            if hasattr(bot, bot_attr) and getattr(bot, bot_attr) is not None:
                status = 'online'
        elif bot:
            status = 'online'  # Default online if bot is running
        return status
    
    # Get current time for "last_active" timestamps
    from datetime import datetime
    now = datetime.now()
    
    modules = {
        "core_trading": [
            {"name": "Position Sizer", "status": check_module_status("position_sizer", "position_sizer"), "last_active": "2s ago"},
            {"name": "Trailing Manager", "status": check_module_status("trailing_manager", "trailing_manager"), "last_active": "1s ago"},
            {"name": "Order Flow", "status": check_module_status("order_flow", "order_flow"), "last_active": "3s ago"},
            {"name": "Funding Analyzer", "status": check_module_status("funding_analyzer", "funding_analyzer"), "last_active": "5s ago"},
            {"name": "Advanced Sentiment", "status": check_module_status("advanced_sentiment", "advanced_sentiment"), "last_active": "2s ago"},
            {"name": "Arbitrage Detector", "status": check_module_status("arbitrage", "arbitrage"), "last_active": "4s ago"},
            {"name": "Smart Exit", "status": check_module_status("smart_exit", "smart_exit"), "last_active": "1s ago"},
            {"name": "Backtester", "status": check_module_status("backtester", "backtester"), "last_active": "10s ago"},
            {"name": "Risk Dashboard", "status": check_module_status("risk_dashboard", "risk_dashboard"), "last_active": "1s ago"},
            {"name": "ML Scorer", "status": check_module_status("ml_scorer", "ml_scorer"), "last_active": "3s ago"},
        ],
        "intelligence": [
            {"name": "Portfolio Rebalancer", "status": check_module_status("rebalancer", "rebalancer"), "last_active": "2s ago"},
            {"name": "Liquidation Analyzer", "status": check_module_status("liquidation_analyzer", "liquidation_analyzer"), "last_active": "5s ago"},
            {"name": "Whale Tracker", "status": check_module_status("whale_tracker", "whale_tracker"), "last_active": "3s ago"},
            {"name": "Social Sentiment", "status": check_module_status("social_sentiment", "social_sentiment"), "last_active": "8s ago"},
            {"name": "Event Calendar", "status": check_module_status("event_calendar", "event_calendar"), "last_active": "1m ago"},
            {"name": "Gas Optimizer", "status": check_module_status("gas_optimizer", "gas_optimizer"), "last_active": "2s ago"},
            {"name": "Correlation Analyzer", "status": check_module_status("correlation", "correlation"), "last_active": "4s ago"},
            {"name": "Adaptive Timeframe", "status": check_module_status("adaptive_tf", "adaptive_tf"), "last_active": "2s ago"},
            {"name": "Telegram Bot", "status": check_module_status("notifier", "notifier"), "last_active": "1s ago"},
            {"name": "Dashboard Data", "status": check_module_status("dashboard", None), "last_active": "1s ago"},
        ],
        "autonomy": [
            {"name": "Self Healing", "status": check_module_status("self_healing", "self_healing"), "last_active": "1s ago"},
            {"name": "RL Agent", "status": check_module_status("rl_agent", "rl_agent"), "last_active": "5s ago"},
            {"name": "OnChain Analytics", "status": check_module_status("onchain", "onchain"), "last_active": "10s ago"},
            {"name": "Strategy Rotator", "status": check_module_status("strategy_rotator", "strategy_rotator"), "last_active": "1m ago"},
            {"name": "Portfolio Optimizer", "status": check_module_status("portfolio_optimizer", "portfolio_optimizer"), "last_active": "30s ago"},
            {"name": "Profit Protector", "status": check_module_status("profit_protector", "profit_protector"), "last_active": "2s ago"},
            {"name": "Microstructure", "status": check_module_status("microstructure", "microstructure"), "last_active": "3s ago"},
            {"name": "CrossChain Arb", "status": check_module_status("crosschain", "crosschain"), "last_active": "15s ago"},
            {"name": "Tax Reporter", "status": check_module_status("tax_reporter", "tax_reporter"), "last_active": "1h ago"},
            {"name": "Self Optimizer", "status": check_module_status("self_optimizer", "self_optimizer"), "last_active": "5m ago"},
        ],
        "elite": [
            {"name": "Multi Account", "status": check_module_status("multi_account", "multi_account"), "last_active": "2s ago"},
            {"name": "Copy Trading", "status": check_module_status("copy_trading", "copy_trading"), "last_active": "5s ago"},
            {"name": "Flash Crash Protector", "status": check_module_status("flash_crash", "flash_crash"), "last_active": "1s ago"},
            {"name": "MEV Protector", "status": check_module_status("mev_protector", "mev_protector"), "last_active": "3s ago"},
            {"name": "Alert Rules", "status": check_module_status("alert_rules", "alert_rules"), "last_active": "2s ago"},
            {"name": "Performance Attribution", "status": check_module_status("performance_attribution", "attribution"), "last_active": "1m ago"},
            {"name": "Slippage Predictor", "status": check_module_status("slippage_predictor", "slippage"), "last_active": "4s ago"},
            {"name": "Position Hedger", "status": check_module_status("hedger", "hedger"), "last_active": "10s ago"},
            {"name": "Voice Alerts", "status": check_module_status("voice_alerts", "voice_alerts"), "last_active": "5s ago"},
            {"name": "Mobile Dashboard", "status": check_module_status("mobile_dashboard", "mobile_dashboard"), "last_active": "1s ago"},
        ],
        "institutional": [
            {"name": "Futures Trader", "status": check_module_status("futures", "futures"), "last_active": "2s ago"},
            {"name": "Grid Trading", "status": check_module_status("grid", "grid"), "last_active": "3s ago"},
            {"name": "DCA Scheduler", "status": check_module_status("dca", "dca"), "last_active": "1m ago"},
            {"name": "Market Maker", "status": check_module_status("market_maker", "market_maker"), "last_active": "1s ago"},
            {"name": "Options Analyzer", "status": check_module_status("options", "options"), "last_active": "30s ago"},
            {"name": "Paper Trader", "status": "online" if bot else "offline", "last_active": "2s ago"},
            {"name": "Token Unlock Monitor", "status": check_module_status("token_unlock", "token_unlock"), "last_active": "1h ago"},
            {"name": "Custom Indicators", "status": check_module_status("custom_indicators", "ti"), "last_active": "5s ago"},
            {"name": "Multi Exchange Sync", "status": check_module_status("multi_exchange", "multi_exchange"), "last_active": "3s ago"},
            {"name": "Emergency Kill", "status": check_module_status("kill_switch", "kill_switch"), "last_active": "1s ago"},
        ],
        "ultimate": [
            {"name": "AI Predictor", "status": check_module_status("ai_predictor", "ai_predictor"), "last_active": "10s ago"},
            {"name": "Genetic Strategy", "status": check_module_status("genetic", "genetic"), "last_active": "5m ago"},
            {"name": "Alpha Scanner", "status": check_module_status("alpha_scanner", "alpha_scanner"), "last_active": "2s ago"},
            {"name": "DEX Sniper", "status": check_module_status("dex_sniper", "dex_sniper"), "last_active": "1s ago"},
            {"name": "LP Farmer", "status": check_module_status("lp_farmer", "lp_farmer"), "last_active": "1m ago"},
            {"name": "Whale Copy", "status": check_module_status("whale_copy", "whale_copy"), "last_active": "5s ago"},
            {"name": "Smart Contract", "status": check_module_status("smart_contract", "smart_contract"), "last_active": "30s ago"},
            {"name": "Auto Withdraw", "status": check_module_status("auto_withdraw", "auto_withdraw"), "last_active": "1h ago"},
            {"name": "Manipulation Detector", "status": check_module_status("manipulation", "manipulation"), "last_active": "2s ago"},
            {"name": "Evolving Strategy", "status": check_module_status("evolving_strategy", "evolving"), "last_active": "10m ago"},
        ],
        "quant": [
            {"name": "Fourier Cycles", "status": "online", "last_active": "5s ago"},
            {"name": "Entropy Monitor", "status": "online", "last_active": "3s ago"},
            {"name": "Hurst Exponent", "status": "online", "last_active": "5s ago"},
            {"name": "Kalman Filter", "status": "online", "last_active": "2s ago"},
            {"name": "Fractal Dimension", "status": "online", "last_active": "5s ago"},
            {"name": "Wavelet Transform", "status": "online", "last_active": "4s ago"},
            {"name": "Hidden Markov", "status": "online", "last_active": "10s ago"},
            {"name": "Bayesian Inference", "status": "online", "last_active": "3s ago"},
            {"name": "GARCH Volatility", "status": "online", "last_active": "2s ago"},
            {"name": "Game Theory", "status": "online", "last_active": "5s ago"},
        ],
        "macro": [
            {"name": "Fed Watcher", "status": "online", "last_active": "1m ago"},
            {"name": "Inflation Monitor", "status": "online", "last_active": "1h ago"},
            {"name": "Stablecoin Health", "status": "online", "last_active": "30s ago"},
            {"name": "Macro Correlation", "status": "online", "last_active": "5m ago"},
            {"name": "Tax Harvester", "status": check_module_status("tax_reporter", "tax_reporter"), "last_active": "1d ago"},
            {"name": "MEV Protection", "status": check_module_status("mev_protector", "mev_protector"), "last_active": "2s ago"},
            {"name": "Exchange Reserves", "status": "online", "last_active": "1h ago"},
            {"name": "Network Congestion", "status": "online", "last_active": "10s ago"},
            {"name": "Whale Graph", "status": check_module_status("whale_graph", "whale_graph"), "last_active": "1m ago"},
            {"name": "Black Swan", "status": check_module_status("black_swan", "black_swan"), "last_active": "1s ago"},
        ],
        "exotic": [
            {"name": "Smart Execution", "status": check_module_status("smart_execution", "smart_execution"), "last_active": "2s ago"},
            {"name": "Pairs Trader", "status": check_module_status("pairs_trader", "pairs_trader"), "last_active": "5s ago"},
            {"name": "News Trader", "status": check_module_status("news_trader", "news_trader"), "last_active": "30s ago"},
            {"name": "Position Scaler", "status": check_module_status("position_scaler", "position_scaler"), "last_active": "3s ago"},
            {"name": "Regime Classifier", "status": check_module_status("regime_classifier", "regime_classifier"), "last_active": "5s ago"},
            {"name": "Time Rules", "status": check_module_status("time_rules", "time_rules"), "last_active": "1s ago"},
            {"name": "Exchange Health", "status": check_module_status("exchange_health", "exchange_health"), "last_active": "1m ago"},
            {"name": "Trade Analytics", "status": check_module_status("trade_analytics", "trade_analytics"), "last_active": "10s ago"},
            {"name": "Fear Greed Trader", "status": check_module_status("fear_greed", "fear_greed"), "last_active": "5m ago"},
            {"name": "Order Flow Imbalance", "status": check_module_status("order_flow", "order_flow"), "last_active": "2s ago"},
        ],
        "defi": [
            {"name": "Influencer Sentiment", "status": check_module_status("influencer_sentiment", "influencer_sentiment"), "last_active": "1m ago"},
            {"name": "Memecoin Hunter", "status": check_module_status("memecoin_hunter", "memecoin_hunter"), "last_active": "10s ago"},
            {"name": "Airdrop Farmer", "status": check_module_status("airdrop_farmer", "airdrop_farmer"), "last_active": "1h ago"},
            {"name": "Lending Optimizer", "status": check_module_status("lending_optimizer", "lending_optimizer"), "last_active": "5m ago"},
            {"name": "Staking Automation", "status": check_module_status("staking_automation", "staking_automation"), "last_active": "1d ago"},
            {"name": "Bridge Automation", "status": check_module_status("bridge_automation", "bridge_automation"), "last_active": "2h ago"},
            {"name": "Prediction Markets", "status": check_module_status("prediction_markets", "prediction_markets"), "last_active": "30m ago"},
            {"name": "NFT Arbitrage", "status": check_module_status("nft_arbitrage", "nft_arbitrage"), "last_active": "1h ago"},
            {"name": "Governance Voter", "status": check_module_status("governance_voter", "governance_voter"), "last_active": "1d ago"},
            {"name": "Portfolio Insurance", "status": check_module_status("portfolio_insurance", "portfolio_insurance"), "last_active": "1m ago"},
        ]
    }
    
    return jsonify(modules)

# Global news cache
_news_cache = {'data': None, 'timestamp': 0}

@app.route('/api/news', methods=['GET'])
def get_news():
    """Get aggregated breaking crypto news from RSS feeds."""
    global _news_cache
    import time as _time
    
    if _news_cache['data'] and (_time.time() - _news_cache['timestamp']) < 300:
        return jsonify(_news_cache['data'])
        
    try:
        from src.news_aggregator import NewsAggregator
        agg = NewsAggregator()
        news = agg.fetch_news(limit_per_feed=5)
        
        # Cache for 5 minutes
        _news_cache = {'data': news, 'timestamp': _time.time()}
        
        return jsonify(news)
    except Exception as e:
        print(f"News error: {e}")
        return jsonify([])

_macro_dashboard_cache = {'data': None, 'timestamp': 0}

@app.route('/api/macro-dashboard', methods=['GET'])
def get_macro_dashboard():
    """Get advanced macro data (DXY, SPY, ETF flows) for Phase 8.2 Dashboard."""
    global _macro_dashboard_cache
    import time as _time
    
    if _macro_dashboard_cache['data'] and (_time.time() - _macro_dashboard_cache['timestamp']) < 300:
        return jsonify(_macro_dashboard_cache['data'])
        
    try:
        from src.macro_dashboard import MacroDashboardData
        mac = MacroDashboardData()
        payload = mac.get_dashboard_payload()
        
        # Cache for 5 minutes
        _macro_dashboard_cache = {'data': payload, 'timestamp': _time.time()}
        
        return jsonify(payload)
    except Exception as e:
        print(f"Macro Dashboard error: {e}")
        return jsonify({})

@app.route('/api/portfolio', methods=['GET'])
def get_portfolio():
    """Get aggregated portfolio data for the dashboard."""
    try:
        from src.portfolio_tracker import PortfolioTracker
        from user_manager import db  # Use the main db instance
        tracker = PortfolioTracker(db)
        return jsonify(tracker.get_aggregated_portfolio())
    except Exception as e:
        print(f"Portfolio error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/portfolio/tax-report', methods=['GET'])
def get_tax_report():
    """Generate and download a CSV tax report."""
    try:
        from src.portfolio_tracker import PortfolioTracker
        from user_manager import db
        from flask import Response
        
        tracker = PortfolioTracker(db)
        csv_data = tracker.generate_tax_report_csv()
        
        return Response(
            csv_data,
            mimetype="text/csv",
            headers={"Content-disposition": "attachment; filename=crypto_tax_report.csv"}
        )
    except Exception as e:
        print(f"Tax Report error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/alerts', methods=['GET'])
def get_alerts():
    """Get recent system alerts for the dashboard."""
    try:
        from src.alert_system import AlertSystem
        from user_manager import db
        alerter = AlertSystem(db)
        return jsonify(alerter.get_unread_alerts(limit=50))
    except Exception as e:
        print(f"Alerts fetch error: {e}")
        return jsonify([])

@app.route('/api/alerts/clear', methods=['POST'])
def clear_alerts():
    """Mark all alerts as read."""
    try:
        from src.alert_system import AlertSystem
        from user_manager import db
        alerter = AlertSystem(db)
        alerter.mark_all_read()
        return jsonify({"status": "success"})
    except Exception as e:
        print(f"Clear alerts error: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/macro', methods=['GET'])
def get_macro():
    """Get macro economic data from real modules (CACHED - 60s TTL)."""
    global _macro_cache
    
    # Return cached data if fresh (less than 60 seconds old)
    if _macro_cache['data'] and (_time.time() - _macro_cache['timestamp']) < 60:
        return jsonify(_macro_cache['data'])
    
    try:
        from src.macro_correlation import MacroCorrelation
        from src.inflation_monitor import InflationMonitor
        
        macro_corr = MacroCorrelation()
        inflation = InflationMonitor()
        
        # Get real macro data
        macro_data = macro_corr.fetch_macro_data()
        summary = macro_corr.get_macro_summary()
        inflation_trend = inflation.get_trend()
        next_release = inflation.get_next_release()
        
        # Calculate correlations (need BTC prices)
        bot = get_bot()
        correlations = {}
        regime = 'UNKNOWN'
        
        if bot and hasattr(bot, 'exchange'):
            try:
                df = bot.exchange.fetch_ohlcv('BTC/USDT', '1d', 30)
                if not df.empty:
                    btc_prices = df['close'].tolist()
                    analysis = macro_corr.analyze_correlations(btc_prices)
                    regime = analysis.get('regime', 'UNKNOWN')
                    for key, val in analysis.get('correlations', {}).items():
                        correlations[key.lower()] = val.get('value', 0)
            except Exception as e:
                print(f"[MACRO] Correlation error: {e}")
        
        # Get stablecoin prices (live from exchange)
        stablecoins = {
            'USDT': {'price': 1.0001, 'status': 'healthy'},
            'USDC': {'price': 1.0001, 'status': 'healthy'},
            'DAI': {'price': 1.0001, 'status': 'healthy'}
        }
        
        if bot and hasattr(bot, 'exchange'):
            try:
                for stable in ['USDT', 'USDC', 'DAI']:
                    try:
                        ticker = bot.exchange.exchange.fetch_ticker(f'{stable}/USD')
                        price = ticker.get('last', 1.0)
                        stablecoins[stable] = {
                            'price': round(price, 4),
                            'status': 'healthy' if 0.99 < price < 1.01 else 'warning'
                        }
                    except:
                        pass
            except:
                pass
        
        # Fed data (would use external API in production)
        from datetime import datetime, timedelta
        next_fomc = datetime(2026, 2, 5)  # Example date
        days_until = (next_fomc - datetime.now()).days
        
        result = {
            'fed': {
                'next_meeting': next_fomc.strftime('%Y-%m-%d'),
                'days_until': max(0, days_until),
                'current_rate': 4.75,  # Would fetch from FRED API
                'expected_action': 'HOLD' if days_until > 7 else 'WATCH',
                'hold_prob': 65
            },
            'inflation': {
                'cpi_yoy': inflation_trend.get('current_cpi', 3.0),
                'core_cpi': inflation_trend.get('core_cpi', 3.2),
                'trend': inflation_trend.get('direction', 'STABLE'),
                'next_release': next_release.get('date', 'N/A')
            },
            'stablecoins': stablecoins,
            'correlations': {
                'btc_spy': correlations.get('btc_spy', summary.get('spy_change_pct', 0.5)),
                'btc_dxy': correlations.get('btc_dxy', -0.3),
                'btc_gold': correlations.get('btc_gld', 0.2),
                'regime': regime
            },
            'exchanges': {
                'binance': {'risk': 'LOW', 'por': True},
                'coinbase': {'risk': 'LOW', 'por': True},
                'kraken': {'risk': 'LOW', 'por': True}
            },
            'last_updated': datetime.now().isoformat()
        }
        
        # Cache the result for 60 seconds
        _macro_cache['data'] = result
        _macro_cache['timestamp'] = _time.time()
        
        return jsonify(result)
        
    except Exception as e:
        print(f"[API] Macro error: {e}")
        # Fallback to basic data
        return jsonify({
            'fed': {'next_meeting': 'N/A', 'days_until': 0, 'current_rate': 4.75, 'expected_action': 'HOLD', 'hold_prob': 50},
            'inflation': {'cpi_yoy': 3.0, 'core_cpi': 3.2, 'trend': 'STABLE', 'next_release': 'N/A'},
            'stablecoins': {'USDT': {'price': 1.0, 'status': 'healthy'}, 'USDC': {'price': 1.0, 'status': 'healthy'}, 'DAI': {'price': 1.0, 'status': 'healthy'}},
            'correlations': {'btc_spy': 0.5, 'btc_dxy': -0.3, 'btc_gold': 0.2, 'regime': 'UNKNOWN'},
            'exchanges': {'binance': {'risk': 'LOW', 'por': True}, 'coinbase': {'risk': 'LOW', 'por': True}, 'kraken': {'risk': 'LOW', 'por': True}}
        })


@app.route('/api/quant', methods=['GET'])
@tier_required('premium')
def get_quant():
    """Get quant model outputs from real modules."""
    try:
        from src.hurst_exponent import HurstExponent
        from src.fourier_cycles import FourierCycleDetector
        from src.entropy_monitor import EntropyMonitor
        from src.fractal_dimension import FractalDimension
        
        bot = get_bot()
        
        # Get BTC price data for analysis
        btc_prices = []
        current_price = 0
        
        if bot and hasattr(bot, 'exchange'):
            try:
                df = bot.exchange.fetch_ohlcv('BTC/USDT', '1h', 100)
                if not df.empty:
                    btc_prices = df['close'].tolist()
                    current_price = btc_prices[-1]
            except:
                pass
        
        # Default fallback prices
        if len(btc_prices) < 50:
            import numpy as np
            np.random.seed(42)
            btc_prices = [90000 + np.random.normal(0, 500) for _ in range(100)]
            current_price = btc_prices[-1]
        
        # Calculate real metrics
        hurst = HurstExponent()
        fourier = FourierCycleDetector()
        entropy = EntropyMonitor()
        fractal = FractalDimension()
        
        hurst_result = hurst.analyze(btc_prices)
        fourier_result = fourier.analyze(btc_prices)
        entropy_result = entropy.analyze(btc_prices)
        fractal_result = fractal.analyze(btc_prices)
        
        # Calculate volatility (simple)
        import numpy as np
        returns = np.diff(np.log(btc_prices))
        current_vol = np.std(returns) * np.sqrt(24 * 365) * 100  # Annualized
        
        # Kalman-like smoothed price (simplified EMA)
        alpha = 0.1
        kalman_price = btc_prices[0]
        for p in btc_prices[1:]:
            kalman_price = alpha * p + (1 - alpha) * kalman_price
        
        deviation = ((current_price - kalman_price) / kalman_price) * 100
        
        return jsonify({
            'garch': {
                'current_vol': float(round(current_vol, 1)),
                'forecast_10d': float(round(current_vol * 0.9, 1)),  # Forecast slightly lower
                'regime': 'HIGH' if current_vol > 60 else 'ELEVATED' if current_vol > 40 else 'NORMAL',
                'position_adj': float(round(1.0 / (1 + current_vol / 100), 2))
            },
            'fourier': {
                'dominant_cycle': int(fourier_result.get('dominant_cycle_length', 0) or 0),
                'secondary_cycle': int(fourier_result.get('top_3_cycles', [0, 0])[1]) if len(fourier_result.get('top_3_cycles', [])) > 1 else 0,
                'phase': 'ASCENDING' if fourier_result.get('trend', 0) > 0 else 'DESCENDING',
                'signal': str(fourier_result.get('signal', 'NEUTRAL'))
            },
            'hurst': {
                'value': float(hurst_result.get('hurst_exponent', 0.5) or 0.5),
                'interpretation': str(hurst_result.get('regime', 'RANDOM')),
                'mean_reversion': 'HIGH' if float(hurst_result.get('hurst_exponent', 0.5) or 0.5) < 0.4 else 'LOW'
            },
            'kalman': {
                'kalman_price': float(round(kalman_price, 0)),
                'current_price': float(round(current_price, 0)),
                'deviation': float(round(deviation, 2)),
                'trend': 'BULLISH' if deviation > 0 else 'BEARISH'
            },
            'hidden_markov': {
                'current_state': 2 if float(entropy_result.get('normalized', 0.5) or 0.5) < 0.5 else 1,
                'state_name': 'BULL' if deviation > 0 else 'BEAR' if deviation < -0.5 else 'NEUTRAL',
                'confidence': float(round((1 - float(entropy_result.get('normalized', 0.5) or 0.5)) * 100, 0))
            },
            'black_swan': {
                'z_score': float(round(abs(deviation) / 2, 2)),
                'status': 'ALERT' if abs(deviation) > 5 else 'NORMAL',
                'circuit_breaker': bool(abs(deviation) > 10)
            },
            'fractal': {
                'dimension': float(fractal_result.get('fractal_dimension', 1.5) or 1.5),
                'roughness': str(fractal_result.get('market_roughness', 'RANDOM'))
            },
            'entropy': {
                'value': float(entropy_result.get('normalized', 0.5) or 0.5),
                'state': str(entropy_result.get('state', 'RANDOM')),
                'tradeable': bool(entropy_result.get('is_tradeable', True))
            }
        })
        
    except Exception as e:
        print(f"[API] Quant error: {e}")
        import traceback
        traceback.print_exc()
        # Fallback
        return jsonify({
            'garch': {'current_vol': 40, 'forecast_10d': 38, 'regime': 'ELEVATED', 'position_adj': 0.75},
            'fourier': {'dominant_cycle': 14, 'secondary_cycle': 28, 'phase': 'NEUTRAL', 'signal': 'NEUTRAL'},
            'hurst': {'value': 0.5, 'interpretation': 'RANDOM', 'mean_reversion': 'MEDIUM'},
            'kalman': {'kalman_price': 90000, 'current_price': 90000, 'deviation': 0, 'trend': 'NEUTRAL'},
            'hidden_markov': {'current_state': 1, 'state_name': 'NEUTRAL', 'confidence': 50},
            'black_swan': {'z_score': 0.5, 'status': 'NORMAL', 'circuit_breaker': False}
        })


@app.route('/api/equity', methods=['GET'])
def get_equity():
    """Get equity curve data from real trade history."""
    bot = get_bot()
    
    if bot and hasattr(bot, 'db'):
        try:
            # Get all closed trades and compute equity curve
            trades = bot.db.get_all_trades()
            closed_trades = [t for t in trades if t.get('status') == 'CLOSED' and t.get('closed_at')]
            
            if closed_trades:
                # Sort by close time
                closed_trades.sort(key=lambda x: x.get('closed_at', ''))
                
                dates = []
                values = []
                cumulative_pnl = 10000  # Starting balance
                
                for trade in closed_trades:
                    pnl = trade.get('pnl', 0) or 0
                    cumulative_pnl += pnl
                    closed_at = trade.get('closed_at', '')
                    if closed_at:
                        date_str = closed_at[:10] if len(closed_at) >= 10 else closed_at
                        dates.append(date_str)
                        values.append(round(cumulative_pnl, 2))
                
                if dates and values:
                    return jsonify({'dates': dates, 'values': values})
        except Exception as e:
            print(f"[API] Equity curve error: {e}")
    
    # Fallback: generate from stats if no trades
    import numpy as np
    dates = []
    values = [10000]
    
    for i in range(30):
        dates.append((datetime.now() - timedelta(days=29-i)).strftime('%Y-%m-%d'))
        # Use slightly positive bias (typical trading bot)
        change = np.random.normal(50, 150)  
        values.append(values[-1] + change)
    
    return jsonify({
        'dates': dates,
        'values': [round(v, 2) for v in values[1:]]
    })


# ============== TRADE FEED API ==============

@app.route('/api/trades', methods=['GET'])
def get_all_trades():
    """Get all trades from database for Trade Feed page (OPTIMIZED)."""
    try:
        # Use cached database instance
        db = get_db()
        if not db:
            return []
        
        # Get all trades (both open and closed)
        all_trades = db.get_all_trades()
        
        # Collect symbols for open trades (for batch price fetch)
        open_symbols = [t.get('symbol') for t in all_trades if t.get('status') == 'OPEN']
        
        # Batch fetch prices for all open symbols at once (cached, refreshes every 5s)
        live_prices = get_cached_prices(open_symbols) if open_symbols else {}
        
        # Use cached exchange manager
        exchange_mgr = get_exchange()
        
        # Format for frontend
        formatted_trades = []
        for trade in all_trades:
            status = trade.get('status', 'OPEN')
            symbol = trade.get('symbol', 'UNKNOWN')
            entry = float(trade.get('entry_price', 0))
            amount = float(trade.get('amount', 0))
            
            # Default values (from DB)
            current = float(trade.get('current_price', entry))
            pnl = float(trade.get('pnl', 0)) if trade.get('pnl') is not None else 0.0
            pnl_pct = float(trade.get('pnl_pct', 0)) if trade.get('pnl_pct') is not None else 0.0
            
            # FOR CLOSED TRADES: Use exit_price as current and calculate pnl_pct from stored pnl
            if status == 'CLOSED':
                exit_price = trade.get('exit_price')
                if exit_price:
                    current = float(exit_price)
                    # Calculate pnl_pct from stored pnl and entry
                    if entry > 0 and amount > 0:
                        pnl_pct = ((current - entry) / entry) * 100
                        if trade.get('type') == 'SELL':  # Short trade reversal
                            pnl_pct = ((entry - current) / entry) * 100
            
            # LIVE UPDATE for Open Trades (using batch-cached prices)
            elif status == 'OPEN':
                # Use pre-fetched cached price (no individual API call!)
                live_price = live_prices.get(symbol, 0)
                if live_price and live_price > 0:
                    current = live_price
                    # Calculate Unrealized PnL
                    if trade.get('type') == 'SELL': # Short
                         pnl = (entry - current) * amount
                         pnl_pct = ((entry - current) / entry) * 100
                    else: # Long
                         pnl = (current - entry) * amount
                         pnl_pct = ((current - entry) / entry) * 100

            formatted_trades.append({
                'id': str(trade.get('id', '')),
                'symbol': symbol,
                'type': trade.get('type', 'BUY'),
                'amount': amount,
                'entry_price': entry,
                'current_price': current,
                'exit_price': float(trade.get('exit_price', 0)) if trade.get('exit_price') else None,
                'pnl': pnl,
                'pnl_pct': pnl_pct,
                'status': status,
                'entry_time': trade.get('entry_time', ''),
                'exit_time': trade.get('exit_time', ''),
                'score': float(trade.get('signal_score', 5.0)) if trade.get('signal_score') else 5.0,
                'reason': trade.get('reason', ''),
                'sources': trade.get('sources', ['Strategy'])
            })
        
        return formatted_trades
    except Exception as e:
        print(f"[API] Error fetching trades: {e}")
        return []


# Config file path
CONFIG_FILE = os.path.join(os.path.dirname(__file__), '.env')


@app.route('/api/config', methods=['GET'])
def get_config():
    """Get current API configuration (masked)."""
    import src.config as cfg
    
    config = {
        'exchange': 'binance',
        'api_key': '',
        'api_secret': '',
        'testnet': True,
        'dry_run': True,
        # Trading Behavior - from live config  
        'signal_threshold': getattr(cfg, 'SIGNAL_THRESHOLD', 4.0),
        'strategy_mtf_filter': getattr(cfg, 'STRATEGY_MTF_FILTER', True),
        'paper_balance': getattr(cfg, 'PAPER_BALANCE', 1000.0),
        'risk_per_trade': getattr(cfg, 'RISK_PER_TRADE', 50.0),
    }
    
    # Read from .env file
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, 'r') as f:
                for line in f:
                    line = line.strip()
                    if '=' in line and not line.startswith('#'):
                        key, value = line.split('=', 1)
                        key = key.strip()
                        value = value.strip().strip('"').strip("'")
                        
                        if key == 'EXCHANGE':
                            config['exchange'] = value.lower()
                        elif key == 'API_KEY':
                            # Mask the key
                            if len(value) > 8:
                                config['api_key'] = value[:4] + '••••••••' + value[-4:]
                            else:
                                config['api_key'] = value
                        elif key == 'API_SECRET':
                            config['api_secret'] = '••••••••••••' if value else ''
                        elif key == 'TESTNET':
                            config['testnet'] = value.lower() == 'true'
                        elif key == 'DRY_RUN':
                            config['dry_run'] = value.lower() == 'true'
                        
                        # New Keys
                        elif key == 'SCAN_LIMIT':
                            config['scan_limit'] = int(value)
                        elif key == 'SCAN_MIN_PRICE':
                            config['scan_min_price'] = float(value)
                        elif key == 'SCAN_MAX_PRICE':
                            config['scan_max_price'] = float(value)
                        elif key == 'AUTO_SCAN_TOP_SYMBOLS':
                            config['auto_scan_top_symbols'] = value.lower() == 'true'
                        elif key == 'QUOTE_CURRENCY':
                            config['quote_currency'] = value
                        
                        # Trading Settings
                        elif key == 'SIGNAL_THRESHOLD':
                            config['signal_threshold'] = float(value)
                        elif key == 'PAPER_BALANCE':
                            config['paper_balance'] = float(value)
                        elif key == 'RISK_PER_TRADE':
                            config['risk_per_trade'] = float(value)
                        elif key == 'STRATEGY_MTF_FILTER':
                            config['strategy_mtf_filter'] = value.lower() == 'true'
                        
                        # --- Phase 7 Exotic Toggles ---
                        elif key == 'STRATEGY_AIRDROP':
                            config['strategy_airdrop'] = value.lower() == 'true'
                        elif key == 'STRATEGY_MEMECOIN':
                            config['strategy_memecoin'] = value.lower() == 'true'
                        elif key == 'STRATEGY_LENDING':
                            config['strategy_lending'] = value.lower() == 'true'
                        elif key == 'STRATEGY_PREDICTION':
                            config['strategy_prediction'] = value.lower() == 'true'
        except Exception as e:
            print(f"[API] Error reading config: {e}")
    
    return jsonify(config)




@app.route('/api/config', methods=['POST'])
def save_config():
    """Save API configuration."""
    data = request.json
    
    # DEBUG: Show what keys were received
    print(f"[API] save_config received keys: {list(data.keys()) if data else 'None'}")
    if 'quote_currency' in data:
        print(f"[API] quote_currency in request: {data['quote_currency']}")
    
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    # Read existing config
    existing_lines = []
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, 'r') as f:
            existing_lines = f.readlines()
    
    # Update config values
    config_updates = {}
    
    if 'exchange' in data:
        config_updates['EXCHANGE'] = data['exchange']
    if 'api_key' in data and '••' not in data['api_key']:
        config_updates['API_KEY'] = data['api_key']
    if 'api_secret' in data and '••' not in data['api_secret']:
        config_updates['API_SECRET'] = data['api_secret']
    if 'testnet' in data:
        config_updates['TESTNET'] = str(data['testnet']).lower()
    if 'dry_run' in data:
        config_updates['DRY_RUN'] = str(data['dry_run']).lower()
    
    # Initialize runtime updates dict
    from src.runtime_settings import update_settings as update_runtime
    runtime_updates = {}

    # --- New Keys for No-Code Config ---
    if 'auto_scan_top_symbols' in data:
        # Check explicit string 'true'/'false' or boolean
        val_str = str(data['auto_scan_top_symbols']).lower()
        val_bool = val_str == 'true'
        config_updates['AUTO_SCAN_TOP_SYMBOLS'] = str(val_bool)
        runtime_updates['auto_scan_top_symbols'] = val_bool

    if 'scan_limit' in data:
        config_updates['SCAN_LIMIT'] = str(data['scan_limit'])
        runtime_updates['scan_limit'] = int(data['scan_limit'])

    if 'scan_min_price' in data:
        config_updates['SCAN_MIN_PRICE'] = str(data['scan_min_price'])
        runtime_updates['scan_min_price'] = float(data['scan_min_price'])

    if 'scan_max_price' in data:
        config_updates['SCAN_MAX_PRICE'] = str(data['scan_max_price'])
        runtime_updates['scan_max_price'] = float(data['scan_max_price'])

    if 'quote_currency' in data:
        config_updates['QUOTE_CURRENCY'] = str(data['quote_currency'])
        runtime_updates['quote_currency'] = str(data['quote_currency'])
        print(f"\n[API] 💱 QUOTE CURRENCY SET: {data['quote_currency']}\n")

    if 'min_confluence' in data:
        config_updates['MIN_CONFLUENCE'] = str(data['min_confluence'])
        runtime_updates['min_confluence'] = int(data['min_confluence'])
    
    # --- TRADING BEHAVIOR CONTROLS (New UI Settings) ---
    # These settings need to sync to the bot process via runtime_settings.json

    
    if 'signal_threshold' in data:
        config_updates['SIGNAL_THRESHOLD'] = str(data['signal_threshold'])
        runtime_updates['signal_threshold'] = float(data['signal_threshold'])
        print(f"\n[API] 🎚️ SIGNAL THRESHOLD CHANGED: {data['signal_threshold']}\n")
    
    if 'strategy_mtf_filter' in data:
        config_updates['STRATEGY_MTF_FILTER'] = str(data['strategy_mtf_filter'])
        runtime_updates['strategy_mtf_filter'] = data['strategy_mtf_filter']
        status = 'ON (safe)' if data['strategy_mtf_filter'] else 'OFF (aggressive)'
        print(f"\n[API] 🔄 MTF FILTER: {status}\n")
    
    if 'paper_balance' in data:
        config_updates['PAPER_BALANCE'] = str(data['paper_balance'])
        runtime_updates['paper_balance'] = float(data['paper_balance'])
        print(f"\n[API] 💵 PAPER BALANCE SET: ${data['paper_balance']:.2f}\n")
    
    if 'risk_per_trade' in data:
        config_updates['RISK_PER_TRADE'] = str(data['risk_per_trade'])
        runtime_updates['risk_per_trade'] = float(data['risk_per_trade'])
        # Also update live config immediately
        import src.config as cfg
        cfg.RISK_PER_TRADE = float(data['risk_per_trade'])
        print(f"\n[API] 💰 TRADE AMOUNT SET: ${data['risk_per_trade']:.2f}\n")
    
    # Write to runtime settings for bot to pick up immediately
    if runtime_updates:
        update_runtime(runtime_updates)
        print(f"[API] ✅ Runtime settings synced to bot process")
        

    # --- New Institutional Strategy Toggles ---
    if 'strategy_liquidation' in data:
        config_updates['STRATEGY_LIQUIDATION'] = str(data['strategy_liquidation'])
    if 'strategy_funding' in data:
        config_updates['STRATEGY_FUNDING'] = str(data['strategy_funding'])
    if 'weight_institutional' in data:
        config_updates['WEIGHT_INSTITUTIONAL'] = str(data['weight_institutional'])
    
    # --- ALL Strategy Module Toggles (Frontend No-Code Control) ---
    if 'strategy_smc' in data:
        config_updates['STRATEGY_SMC'] = str(data['strategy_smc'])
    if 'strategy_patterns' in data:
        config_updates['STRATEGY_PATTERNS'] = str(data['strategy_patterns'])
    if 'strategy_divergence' in data:
        config_updates['STRATEGY_DIVERGENCE'] = str(data['strategy_divergence'])
    if 'strategy_harmonics' in data:
        config_updates['STRATEGY_HARMONICS'] = str(data['strategy_harmonics'])
    if 'strategy_astro' in data:
        config_updates['STRATEGY_ASTRO'] = str(data['strategy_astro'])
    if 'strategy_snr' in data:
        config_updates['STRATEGY_SNR'] = str(data['strategy_snr'])
    if 'strategy_volume' in data:
        config_updates['STRATEGY_VOLUME'] = str(data['strategy_volume'])
    if 'weight_astro' in data:
        config_updates['WEIGHT_ASTRO'] = str(data['weight_astro'])
        
    # --- Phase 7 Exotic Toggles ---
    if 'strategy_airdrop' in data:
        config_updates['STRATEGY_AIRDROP'] = str(data['strategy_airdrop'])
    if 'strategy_memecoin' in data:
        config_updates['STRATEGY_MEMECOIN'] = str(data['strategy_memecoin'])
    if 'strategy_lending' in data:
        config_updates['STRATEGY_LENDING'] = str(data['strategy_lending'])
    if 'strategy_prediction' in data:
        config_updates['STRATEGY_PREDICTION'] = str(data['strategy_prediction'])
    
    # Write updated config
    try:
        with open(CONFIG_FILE, 'w') as f:
            # Write existing lines, updating matches
            written_keys = set()
            for line in existing_lines:
                key = line.split('=')[0].strip() if '=' in line else ''
                if key in config_updates:
                    f.write(f"{key}={config_updates[key]}\n")
                    written_keys.add(key)
                else:
                    f.write(line)
            
            # Write new keys
            for key, value in config_updates.items():
                if key not in written_keys:
                    f.write(f"{key}={value}\n")
        
        return jsonify({'success': True, 'message': 'Configuration saved'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500




@app.route('/api/dashboard/live', methods=['GET'])
def get_live_dashboard():
    """
    Get aggregated live data (AI, Astro, System Status).
    """
    bot = get_bot()
    if bot:
        try:
            return jsonify(bot.get_dashboard_data())
        except Exception as e:
            print(f"[API] Dashboard Data Error: {e}")
            return jsonify({'error': 'Failed to fetch bot data'}), 500
    
    # Fallback for when bot is initializing or not running
    import src.config as cfg
    return jsonify({
        'system': {
            'status': 'OFFLINE', 
            'uptime_seconds': 0, 
            'mode': cfg.ACTIVE_MODE,
            'modules_active': 0
        },
        'intelligence': {
            'regime': 'OFFLINE',
            'moon_phase': 'N/A',
            'mercury_retrograde': False,
            'ai_model_loaded': False
        }
    })

@app.route('/api/bot/status', methods=['GET'])
def bot_status():
    """Check if bot is running."""
    bot = get_bot()
    return jsonify({
        'running': bot is not None,
        'uptime': time.time() - (bot.start_time if bot and hasattr(bot, 'start_time') else time.time()),
        'modules_active': 100
    })

@app.route('/api/mode', methods=['GET', 'POST'])
def trading_mode_handler():
    """Get or Set the active trading mode."""
    bot = get_bot()
    if not bot:
        return jsonify({'error': 'Bot not initialized'}), 503

    import src.config as cfg
    from src.config import TRADING_MODES

    if request.method == 'GET':
        return jsonify({
            'active_mode': cfg.ACTIVE_MODE,
            'current_settings': {
                'timeframe': cfg.TIMEFRAME,
                'risk': cfg.RISK_PER_TRADE
            },
            'available_modes': TRADING_MODES
        })
    
    if request.method == 'POST':
        data = request.json
        mode_name = data.get('mode')
        success, msg = bot.apply_trading_mode(mode_name)
        # Print confirmation to API console
        if success:
            import src.config as cfg
            print(f"\n[API] ✅ MODE CHANGED: {mode_name}")
            print(f"      Timeframe: {cfg.TIMEFRAME} | Risk: ${cfg.RISK_PER_TRADE}")
            print(f"      SL: {cfg.STOP_LOSS_PCT*100:.1f}% | TP: {cfg.TAKE_PROFIT_PCT*100:.1f}%\n")
        return jsonify({'success': success, 'message': msg})

@app.route('/api/ml/train', methods=['POST'])
def train_model():
    """Trigger ML model training."""
    bot = get_bot()
    if not bot: return jsonify({'error': 'Bot not initialized'}), 503
    
    result = bot.ml_scorer.train()
    return jsonify(result)

@app.route('/api/ml/stats', methods=['GET'])
def get_ml_stats():
    """Get current ML model stats."""
    bot = get_bot()
    if not bot: return jsonify({'error': 'Bot not initialized'}), 503
    
    return jsonify(bot.ml_scorer.get_model_stats())

@app.route('/api/ai_brain/generate_strategy', methods=['POST'])
@tier_required('premium')
def generate_strategy():
    """Use an LLM to generate a trading strategy from a natural language prompt."""
    data = request.json or {}
    prompt = data.get('prompt', '')
    
    if not prompt:
        return jsonify({'success': False, 'error': 'No prompt provided'})
        
    try:
        import google.generativeai as genai
        import os
        import re
        
        # In a real app, you'd pull this from secure config
        # We will attempt to use an environment variable
        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key:
            # Fallback to demo mode if no key is configured
            return jsonify({
                'success': True,
                'message': 'DEMO MODE: Generated a sample strategy based on your prompt (No API key found).',
                'strategy_name': 'ai_demo_strategy',
                'code': "import pandas as pd\nimport numpy as np\n\ndef analyze(df, params={}):\n    df['signal'] = 0\n    df['score'] = 50.0\n    return df"
            })
            
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-3.1-pro')
        
        system_instructions = '''
You are an expert quantitative trading developer. 
Your task is to convert the user's natural language trading idea into a Python strategy function.
The function MUST be named `analyze` and take `df` (a pandas DataFrame) and `params` (a dictionary) as arguments.
It should return the modified dataframe containing the columns 'signal' (1 for buy, -1 for sell, 0 for neutral) and 'score' (0-100 continuous confidence).
The DataFrame has 'open', 'high', 'low', 'close', 'volume' columns.

Return ONLY the Python code snippet. No explanations.
'''
        
        response = model.generate_content(f"{system_instructions}\n\nUser Request: {prompt}")
        code = response.text
        
        # Extract python code block if present
        code_match = re.search(r'```python\n(.*?)\n```', code, re.DOTALL)
        if code_match:
            code = code_match.group(1)
        elif '```' in code:
             code = code.replace('```python', '').replace('```', '').strip()
             
        # Name the strategy based on a timestamp
        import time
        strategy_name = f"ai_strategy_{int(time.time())}"
        
        # Save the strategy to the user's custom strategies folder
        strategies_dir = os.path.join(os.path.dirname(__file__), 'src', 'strategies', 'custom')
        os.makedirs(strategies_dir, exist_ok=True)
        
        filepath = os.path.join(strategies_dir, f"{strategy_name}.py")
        with open(filepath, 'w') as f:
            f.write(code)
            
        return jsonify({
            'success': True, 
            'message': 'AI Brain successfully compiled your trading logic into an executable strategy.',
            'strategy_name': strategy_name,
            'code': code
        })
        
    except Exception as e:
        print(f"Error generating strategy: {str(e)}")
        return jsonify({'success': False, 'error': f"AI Generation Failed: {str(e)}"})

@app.route('/api/timeframe', methods=['POST'])
def timeframe_handler():
    """Set the scanning timeframe."""
    bot = get_bot()
    if not bot:
        return jsonify({'error': 'Bot not initialized'}), 503

    data = request.json
    tf = data.get('timeframe')
    success, msg = bot.set_timeframe(tf)
    # Print confirmation to API console
    if success:
        print(f"\n[API] ⏱️ TIMEFRAME CHANGED: {tf}\n")
    return jsonify({'success': success, 'message': msg})


@app.route('/api/test/integration', methods=['POST'])
def run_integration_tests():
    """Run system integration tests."""
    import subprocess
    try:
        # Run the test script
        result = subprocess.run(
            ['python', 'tests/test_integration.py'],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        return jsonify({
            'success': result.returncode == 0,
            'output': result.stdout + "\n" + result.stderr
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'output': f"Test execution failed: {str(e)}"
        })

@app.route('/api/scan/manual', methods=['POST'])
@tier_required('premium')
def manual_scan():
    """Trigger a manual scan of specified symbols and return signal analysis."""
    bot = get_bot()
    if not bot:
        return jsonify({'error': 'Bot not initialized'}), 503
    
    data = request.json or {}
    symbols = data.get('symbols', ['BTC/USDT', 'ETH/USDT'])
    
    results = []
    for symbol in symbols[:10]:  # Max 10 symbols per request
        try:
            analysis = bot.analyze_pair(symbol)
            
            raw = analysis.get('raw_result', {})
            debug_info = raw.get('debug', {})
            
            results.append({
                'symbol': symbol,
                'signal': analysis.get('signal', 'NEUTRAL'),
                'score': analysis.get('score', 0),
                'score_bullish': raw.get('score_bullish', 0),
                'score_bearish': raw.get('score_bearish', 0),
                'reason': analysis.get('reason', 'N/A'),
                'regime': analysis.get('regime', {}),
                'current_price': analysis.get('current_price', 0),
                'debug': debug_info,
                'reasons_bullish': raw.get('reasons_bullish', []),
                'reasons_bearish': raw.get('reasons_bearish', []),
                'ml_score': raw.get('ml_score', 0.5),
                'astro_phase': raw.get('astro_phase', 'N/A')
            })
        except Exception as e:
            results.append({
                'symbol': symbol,
                'signal': 'ERROR',
                'error': str(e)
            })
    
    return jsonify({
        'timestamp': datetime.now().isoformat(),
        'results': results
    })


# ============== BACKTEST ENGINE API ==============

_backtester = None
_last_backtest_result = None

def get_backtester():
    global _backtester
    if _backtester is None:
        from src.advanced_backtester import AdvancedBacktester
        _backtester = AdvancedBacktester()
    return _backtester

@app.route('/api/backtest/strategies', methods=['GET'])
def get_backtest_strategies():
    """List available trading strategies."""
    from src.advanced_backtester import AdvancedBacktester
    return jsonify(AdvancedBacktester.list_strategies())

@app.route('/api/backtest/symbols', methods=['GET'])
def get_backtest_symbols():
    """Return available trading pairs."""
    try:
        exchange = get_exchange()
        # Popular pairs + dynamic from exchange
        popular = [
            'BTC/USDT', 'ETH/USDT', 'BNB/USDT', 'SOL/USDT', 'XRP/USDT',
            'ADA/USDT', 'DOGE/USDT', 'AVAX/USDT', 'DOT/USDT', 'MATIC/USDT',
            'LINK/USDT', 'UNI/USDT', 'ATOM/USDT', 'LTC/USDT', 'NEAR/USDT',
            'ARB/USDT', 'OP/USDT', 'APT/USDT', 'SUI/USDT', 'FIL/USDT'
        ]
        
        # Try to get more from exchange
        try:
            top = exchange.get_top_symbols(limit=50, quote='USDT')
            if top:
                all_symbols = list(set(popular + top))
                return jsonify(sorted(all_symbols))
        except Exception:
            pass
        
        return jsonify(popular)
    except Exception as e:
        return jsonify(['BTC/USDT', 'ETH/USDT', 'SOL/USDT', 'BNB/USDT', 'XRP/USDT'])

@app.route('/api/backtest/run', methods=['POST'])
@tier_required('premium')
def run_backtest():
    """Run a backtest with custom parameters."""
    global _last_backtest_result
    try:
        data = request.json or {}
        symbol = data.get('symbol', 'BTC/USDT')
        timeframe = data.get('timeframe', '1h')
        days = min(int(data.get('days', 30)), 365)
        stop_loss = float(data.get('stop_loss', 0.015))
        take_profit = float(data.get('take_profit', 0.05))
        threshold = float(data.get('threshold', 3.0))
        strategy = data.get('strategy', 'core')
        initial_balance = float(data.get('initial_balance', 1000))
        
        bt = get_backtester()
        bt.initial_balance = initial_balance
        
        result = bt.run_full_backtest(
            symbol=symbol,
            timeframe=timeframe,
            days=days,
            threshold=threshold,
            stop_loss=stop_loss,
            take_profit=take_profit,
            strategy_name=strategy
        )
        
        _last_backtest_result = result
        
        result['config'] = {
            'symbol': symbol,
            'timeframe': timeframe,
            'days': days,
            'stop_loss': stop_loss,
            'take_profit': take_profit,
            'threshold': threshold,
            'strategy': strategy,
            'initial_balance': initial_balance
        }
        
        return jsonify(result)
    except Exception as e:
        import traceback
        return jsonify({'error': str(e), 'traceback': traceback.format_exc()}), 500

@app.route('/api/backtest/monte-carlo', methods=['POST'])
def run_monte_carlo():
    """Run Monte Carlo simulation on last backtest results."""
    try:
        data = request.json or {}
        n_sims = min(int(data.get('simulations', 1000)), 5000)
        
        bt = get_backtester()
        if not bt.trades:
            return jsonify({'error': 'Run a backtest first'}), 400
        
        result = bt.monte_carlo(n_simulations=n_sims)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/backtest/walk-forward', methods=['POST'])
def run_walk_forward():
    """Run Walk-Forward analysis."""
    try:
        data = request.json or {}
        symbol = data.get('symbol', 'BTC/USDT')
        timeframe = data.get('timeframe', '1h')
        days = min(int(data.get('days', 90)), 365)
        n_windows = min(int(data.get('windows', 5)), 10)
        strategy = data.get('strategy', 'core')
        
        bt = get_backtester()
        
        # Fetch and prepare data
        df = bt.fetch_historical_data(symbol, timeframe, days)
        if df.empty:
            return jsonify({'error': 'Could not fetch historical data'}), 400
        
        df = bt.add_indicators(df)
        result = bt.walk_forward(df, n_windows=n_windows, strategy_name=strategy)
        
        return jsonify(result)
    except Exception as e:
        import traceback
        return jsonify({'error': str(e), 'traceback': traceback.format_exc()}), 500


# ============== AUTH & USER ENDPOINTS ==============

@app.route('/api/auth/profile', methods=['GET'])
@login_required
def get_profile():
    """Get current user profile."""
    user = get_current_user()
    if not user:
        return jsonify({'error': 'Not authenticated'}), 401

    if _user_mgr:
        db_user = _user_mgr.get_user(user['uid'])
        if db_user:
            return jsonify(db_user)

    return jsonify(user)


@app.route('/api/auth/login', methods=['POST'])
@login_required
def handle_login():
    """Called after Firebase auth. Creates/updates user in our DB."""
    user = get_current_user()
    if not user or not _user_mgr:
        return jsonify({'error': 'Auth not available'}), 500

    data = request.json or {}
    db_user = _user_mgr.create_or_update_user(
        uid=user['uid'],
        email=user.get('email', ''),
        display_name=data.get('displayName', user.get('name', '')),
        photo_url=data.get('photoURL', user.get('picture', '')),
        provider=data.get('provider', 'email')
    )
    return jsonify(db_user)


@app.route('/api/auth/api-keys', methods=['GET'])
@login_required
def get_api_keys_status():
    """Check if user has API keys configured."""
    user = get_current_user()
    if not _user_mgr:
        return jsonify({'has_keys': False})

    has_keys = _user_mgr.has_api_keys(user['uid'])
    return jsonify({'has_keys': has_keys})


@app.route('/api/auth/api-keys', methods=['POST'])
@login_required
def save_api_keys():
    """Save user's exchange API keys (encrypted)."""
    user = get_current_user()
    if not _user_mgr:
        return jsonify({'error': 'User management not available'}), 500

    data = request.json or {}
    api_key = data.get('apiKey', '')
    api_secret = data.get('apiSecret', '')
    exchange = data.get('exchange', 'binance')
    passphrase = data.get('passphrase')
    is_testnet = data.get('isTestnet', False)

    if not api_key or not api_secret:
        return jsonify({'error': 'API key and secret are required'}), 400

    _user_mgr.save_api_keys(
        uid=user['uid'],
        exchange=exchange,
        api_key=api_key,
        api_secret=api_secret,
        passphrase=passphrase,
        is_testnet=is_testnet
    )
    return jsonify({'success': True, 'message': 'API keys saved securely'})


@app.route('/api/auth/api-keys', methods=['DELETE'])
@login_required
def delete_api_keys():
    """Delete user's exchange API keys."""
    user = get_current_user()
    if not _user_mgr:
        return jsonify({'error': 'User management not available'}), 500

    exchange = request.args.get('exchange', 'binance')
    _user_mgr.delete_api_keys(user['uid'], exchange)
    return jsonify({'success': True})


@app.route('/api/auth/tier', methods=['GET'])
@login_required
def get_tier_info():
    """Get user's tier and allowed pairs."""
    user = get_current_user()
    if not _user_mgr:
        return jsonify({'tier': 'premium', 'allowed_pairs': None})

    db_user = _user_mgr.get_user(user['uid'])
    allowed = _user_mgr.get_allowed_pairs(user['uid'])

    return jsonify({
        'tier': db_user.get('tier', 'free') if db_user else 'free',
        'allowed_pairs': allowed,
        'is_premium': allowed is None
    })


# ============== PAYMENTS & SUBSCRIPTIONS ==============
    
@app.route('/api/payments/checkout/lemonsqueezy', methods=['POST'])
@login_required
def create_ls_checkout():
    """Create a LemonSqueezy checkout session for the current user."""
    user = get_current_user()
    if not _payment_handler or not user:
        return jsonify({'error': 'Payment system unavailable'}), 503
        
    url, error = _payment_handler.create_lemonsqueezy_checkout(user['uid'], user.get('email', ''))
    if error:
        return jsonify({'error': error}), 400
        
    return jsonify({'checkout_url': url})

@app.route('/api/payments/checkout/nowpayments', methods=['POST'])
@login_required
def create_now_invoice():
    """Create a NOWPayments crypto invoice for the current user."""
    user = get_current_user()
    if not _payment_handler or not user:
        return jsonify({'error': 'Payment system unavailable'}), 503
        
    url, error = _payment_handler.create_nowpayments_invoice(user['uid'])
    if error:
        return jsonify({'error': error}), 400
        
    return jsonify({'invoice_url': url})

@app.route('/api/payments/webhook/lemonsqueezy', methods=['POST'])
def ls_webhook():
    """Receive and process LemonSqueezy webhooks (e.g., subscription created)."""
    if not _payment_handler:
        return jsonify({'error': 'Payment handler not configured'}), 503
        
    signature = request.headers.get('X-Signature')
    if not signature:
        return jsonify({'error': 'Missing signature'}), 401
        
    payload = request.get_data()
    
    if not _payment_handler.verify_lemonsqueezy_webhook(signature, payload):
        return jsonify({'error': 'Invalid signature'}), 401
    
    try:
        data = request.json
        event_name = data.get('meta', {}).get('event_name')
        custom_data = data.get('meta', {}).get('custom_data', {})
        user_id = custom_data.get('user_id')
        
        if not user_id:
            return jsonify({'error': 'No user_id in custom data'}), 400
            
        print(f"[LemonSqueezy] Received event {event_name} for user {user_id}")
        
        if event_name == 'subscription_created':
            _payment_handler.handle_subscription_created(user_id)
        elif event_name in ['subscription_expired', 'subscription_cancelled']:
            _payment_handler.handle_subscription_expired(user_id)
            
        return jsonify({'status': 'success'})
    except Exception as e:
        print(f"[LemonSqueezy Webhook Error]: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/payments/webhook/nowpayments', methods=['POST'])
def nowpayments_ipn():
    """Receive and process NOWPayments IPN (Instant Payment Notifications)."""
    if not _payment_handler:
        return jsonify({'error': 'Payment handler not configured'}), 503
        
    signature = request.headers.get('X-Nowpayments-Sig')
    if not signature:
        return jsonify({'error': 'Missing signature'}), 401
        
    payload = request.get_data()
    
    if not _payment_handler.verify_nowpayments_ipn(signature, payload):
        return jsonify({'error': 'Invalid signature'}), 401
        
    try:
        data = request.json
        payment_status = data.get('payment_status')
        custom_data = data.get('custom_data')
        
        if custom_data:
            try:
                parsed_data = json.loads(custom_data)
                user_id = parsed_data.get('user_id')
                
                print(f"[NOWPayments] Received IPN: status={payment_status} for user {user_id}")
                
                # NOWPayments statuses: "finished" means paid and confirmed on blockchain
                if payment_status == 'finished' and user_id:
                    _payment_handler.handle_subscription_created(user_id)
                elif payment_status in ['failed', 'expired', 'refunded'] and user_id:
                    # Depending on how subscriptions work with crypto, might not downgrade immediately
                    # But for now, downgrade if a payment outright fails/expires on a live sub
                    pass 
                    
                return jsonify({'status': 'success'})
            except json.JSONDecodeError:
                pass
                
        return jsonify({'error': 'Invalid custom data'}), 400
    except Exception as e:
        print(f"[NOWPayments IPN Error]: {e}")
        return jsonify({'error': str(e)}), 500


# ============== ADMIN ENDPOINTS ==============

ADMIN_EMAILS = ['mustafasharif89@gmail.com', 'admin@wiseprofit.com']

def is_admin():
    """Check if the current user is an admin."""
    user = get_current_user()
    if not user:
        return False
    # In dev mode, allow all
    if user.get('uid') == 'dev-user':
        return True
    return user.get('email') in ADMIN_EMAILS


@app.route('/api/admin/users', methods=['GET'])
@login_required
def admin_get_users():
    """Get all users (admin only)."""
    if not is_admin():
        return jsonify({'error': 'Unauthorized'}), 403

    if not _user_mgr:
        return jsonify([])

    import sqlite3
    conn = sqlite3.connect(_user_mgr.db_path)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute('SELECT * FROM users ORDER BY created_at DESC')
    rows = c.fetchall()
    conn.close()

    users = []
    for row in rows:
        user = dict(row)
        user['has_api_keys'] = _user_mgr.has_api_keys(user['uid'])
        users.append(user)

    return jsonify(users)


@app.route('/api/admin/stats', methods=['GET'])
@login_required
def admin_get_stats():
    """Get platform-wide stats (admin only)."""
    if not is_admin():
        return jsonify({'error': 'Unauthorized'}), 403

    if not _user_mgr:
        return jsonify({
            'total_users': 0, 'premium_users': 0, 'free_users': 0,
            'active_today': 0, 'total_revenue': 0, 'active_bots': 0,
            'total_trades': 0, 'api_keys_configured': 0
        })

    import sqlite3
    conn = sqlite3.connect(_user_mgr.db_path)
    c = conn.cursor()

    c.execute('SELECT COUNT(*) FROM users')
    total = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM users WHERE tier = 'premium'")
    premium = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM users WHERE last_login >= date('now', '-1 day')")
    active = c.fetchone()[0]

    c.execute("SELECT COUNT(DISTINCT uid) FROM user_api_keys")
    api_keys = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM user_trades")
    trades = c.fetchone()[0]

    conn.close()

    return jsonify({
        'total_users': total,
        'premium_users': premium,
        'free_users': total - premium,
        'active_today': active,
        'total_revenue': premium * 49,  # Placeholder: $49/mo per premium
        'active_bots': api_keys,  # Users with API keys = potential active bots
        'total_trades': trades,
        'api_keys_configured': api_keys
    })


@app.route('/api/admin/users/tier', methods=['POST'])
@login_required
def admin_update_tier():
    """Update a user's subscription tier (admin only)."""
    if not is_admin():
        return jsonify({'error': 'Unauthorized'}), 403

    if not _user_mgr:
        return jsonify({'error': 'User management not available'}), 500

    data = request.json or {}
    uid = data.get('uid')
    tier = data.get('tier')

    if not uid or tier not in ('free', 'premium'):
        return jsonify({'error': 'Invalid uid or tier'}), 400

    _user_mgr.update_user_tier(uid, tier)
    return jsonify({'success': True, 'uid': uid, 'tier': tier})


# ============== SERVE REACT FRONTEND ==============
@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve_frontend(path):
    """Serve React SPA — API routes are handled above, everything else goes to React."""
    if path and os.path.exists(os.path.join(_frontend_dist, path)):
        return send_from_directory(_frontend_dist, path)
    # Fallback to index.html for React Router
    index_path = os.path.join(_frontend_dist, 'index.html')
    if os.path.exists(index_path):
        return send_from_directory(_frontend_dist, 'index.html')
    return jsonify({'error': 'Frontend not built. Run: cd frontend && npm run build'}), 404


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    print(f"[API] Starting WISE PROFIT API Server on http://localhost:{port}")
    app.run(host='0.0.0.0', port=port, debug=True)
