import sqlite3
import os
from datetime import datetime

class DatabaseManager:
    """
    Handles SQLite database operations for storing trade history and performance metrics.
    """
    def __init__(self, db_name="trading_bot.db"):
        self.db_name = db_name
        self._initialize_db()

    def _get_connection(self):
        return sqlite3.connect(self.db_name)

    def _initialize_db(self):
        """Creates the necessary tables if they don't exist."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            # Trades Table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS trades (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    exchange TEXT,
                    symbol TEXT,
                    type TEXT, -- BUY/SELL
                    entry_price REAL,
                    exit_price REAL,
                    amount REAL,
                    pnl REAL,
                    fee REAL,
                    entry_time TIMESTAMP,
                    exit_time TIMESTAMP,
                    reason TEXT,
                    status TEXT, -- OPEN/CLOSED
                    stop_loss REAL,
                    take_profit REAL
                )
            ''')
            # Migration: Add SL/TP columns to existing databases
            try:
                cursor.execute('ALTER TABLE trades ADD COLUMN stop_loss REAL')
            except: pass
            try:
                cursor.execute('ALTER TABLE trades ADD COLUMN take_profit REAL')
            except: pass
            # Settings/State Table (optional, for persistent bot state)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS system_state (
                    key TEXT PRIMARY KEY,
                    value TEXT
                )
            ''')
            # Signals Table for Real-Time Dashboard
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS signal_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    symbol TEXT,
                    type TEXT, -- BUY/SELL/NEUTRAL
                    price REAL,
                    score REAL,
                    reasons TEXT,
                    timestamp TIMESTAMP
                )
            ''')
            # AI Training Data Table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS training_data (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    trade_id INTEGER,
                    symbol TEXT,
                    features_json TEXT, -- Snapshotted metrics (RSI, ADX...)
                    outcome INTEGER DEFAULT NULL, -- 1=WIN, 0=LOSS (Filled after trade close)
                    timestamp TIMESTAMP,
                    FOREIGN KEY(trade_id) REFERENCES trades(id)
                )
            ''')
            conn.commit()

    def log_trade_entry(self, exchange, symbol, trade_type, price, amount, reason, stop_loss=None, take_profit=None):
        """Logs the start of a trade with optional SL/TP levels."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO trades (exchange, symbol, type, entry_price, amount, entry_time, reason, status, stop_loss, take_profit)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (exchange, symbol, trade_type, price, amount, datetime.now().isoformat(), reason, 'OPEN', stop_loss, take_profit))
            conn.commit()
            return cursor.lastrowid

    def log_trade_exit(self, trade_id, exit_price, pnl, fee=0):
        """Updates an existing trade with exit info."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE trades
                SET exit_price = ?, pnl = ?, fee = ?, exit_time = ?, status = 'CLOSED'
                WHERE id = ?
            ''', (exit_price, pnl, fee, datetime.now().isoformat(), trade_id))
            conn.commit()
            
        # Update ML Label
        self.update_training_outcome(trade_id, pnl)

    def log_training_snapshot(self, trade_id, symbol, features_json):
        """Logs ML features at the moment of trade entry."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO training_data (trade_id, symbol, features_json, timestamp)
                VALUES (?, ?, ?, ?)
            ''', (trade_id, symbol, features_json, datetime.now().isoformat()))
            conn.commit()

    def update_training_outcome(self, trade_id, pnl):
        """Updates the outcome label for ML training."""
        outcome = 1 if pnl > 0 else 0
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE training_data
                SET outcome = ?
                WHERE trade_id = ?
            ''', (outcome, trade_id))
            conn.commit()

    def get_all_trades(self):
        """Fetches all trades from the database."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM trades ORDER BY entry_time DESC')
            columns = [column[0] for column in cursor.description]
            return [dict(zip(columns, row)) for row in cursor.fetchall()]

    def get_active_trades(self):
        """Fetches currently open trades."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM trades WHERE status = 'OPEN'")
            columns = [column[0] for column in cursor.description]
            return [dict(zip(columns, row)) for row in cursor.fetchall()]

    def get_performance_summary(self):
        """Calculates high-level metrics."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT 
                    COUNT(*) as total_trades,
                    SUM(CASE WHEN pnl > 0 THEN 1 ELSE 0 END) as wins,
                    SUM(pnl) as net_pnl,
                    AVG(pnl) as avg_trade
                FROM trades 
                WHERE status = 'CLOSED'
            ''')
            row = cursor.fetchone()
            if not row or row[0] == 0:
                return None
            
            total, wins, net_pnl, avg = row
            win_rate = (wins / total * 100) if total > 0 else 0
            return {
                "total_trades": total,
                "win_rate": win_rate,
                "net_pnl": net_pnl,
                "avg_trade": avg
            }

    def get_timeframe_stats(self):
        """Fetches stats for Daily and Weekly windows."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            # Daily (Last 24h)
            cursor.execute("SELECT SUM(pnl) FROM trades WHERE status = 'CLOSED' AND exit_time > datetime('now', '-1 day')")
            daily_pnl = cursor.fetchone()[0] or 0.0
            
            # Weekly (Last 7 days)
            cursor.execute("SELECT SUM(pnl) FROM trades WHERE status = 'CLOSED' AND exit_time > datetime('now', '-7 days')")
            weekly_pnl = cursor.fetchone()[0] or 0.0
            
            return {
                "daily_pnl": daily_pnl,
                "weekly_pnl": weekly_pnl
            }

    def get_trades_by_timeframe(self, timeframe='daily'):
        """Fetches list of trades filtered by timeframe."""
        delta_str = "-1 day" if timeframe == 'daily' else "-7 days"
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(f"SELECT * FROM trades WHERE exit_time > datetime('now', '{delta_str}') ORDER BY exit_time DESC")
            columns = [column[0] for column in cursor.description]
            return [dict(zip(columns, row)) for row in cursor.fetchall()]

    def log_signal(self, symbol, signal_type, price, score, reasons):
        """Logs a trading signal (including neutrals)."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO signal_logs (symbol, type, price, score, reasons, timestamp)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (symbol, signal_type, price, score, str(reasons), datetime.now().isoformat()))
            conn.commit()

    def get_recent_signals(self, limit=50):
        """Fetches the most recent signals."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            try:
                cursor.execute('SELECT * FROM signal_logs ORDER BY timestamp DESC LIMIT ?', (limit,))
                columns = [column[0] for column in cursor.description]
                
                signals = []
                for row in cursor.fetchall():
                    sig = dict(zip(columns, row))
                    # Normalize time for frontend
                    try:
                        dt = datetime.fromisoformat(sig['timestamp'])
                        sig['time'] = dt.strftime("%H:%M:%S")
                    except:
                        sig['time'] = sig['timestamp']
                        
                    # Normalize fields
                    sig['signal'] = sig['type']
                    sig['modules'] = sig['reasons'] # mapped
                    signals.append(sig)
                    
                return signals
            except Exception:
                return []

    def get_training_data(self):
        """Fetches labeled training data (features + outcome)."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT features_json, outcome FROM training_data WHERE outcome IS NOT NULL")
            return cursor.fetchall()
