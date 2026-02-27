"""
Smart Push Alerting System
Sends critical real-time alerts to the user via WebSockets or Telegram.
"""
import logging
from datetime import datetime
import json
import requests

class AlertSystem:
    """
    Tier 4 Module: Smart Alert System
    Detects critical market conditions and dispatches alerts.
    """
    
    def __init__(self, db_manager):
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger("AlertSystem")
        self.db = db_manager
        
        # Load config for Telegram
        import src.config as cfg
        self.telegram_token = getattr(cfg, 'TELEGRAM_BOT_TOKEN', '')
        self.telegram_chat_id = getattr(cfg, 'TELEGRAM_CHAT_ID', '')
        self.telegram_enabled = bool(self.telegram_token and self.telegram_chat_id)
        
        # Keep track of recent alerts to prevent spam (cooldowns)
        self.recent_alerts = {}
        
    def dispatch_alert(self, title: str, message: str, level: str = 'INFO', category: str = 'SYSTEM'):
        """
        Main entry point to fire an alert.
        Routes to DB (for UI notifications) and Telegram if configured.
        Levels: INFO, WARNING, CRITICAL, SUCCESS
        """
        # 1. Anti-Spam Cooldown Check
        alert_hash = f"{category}_{title}"
        now = datetime.now()
        if alert_hash in self.recent_alerts:
            # 5-minute cooldown for exact same alert category/title
            if (now - self.recent_alerts[alert_hash]).total_seconds() < 300:
                return
        
        self.recent_alerts[alert_hash] = now
        
        # Formatting
        icon_map = {
            'INFO': 'ℹ️',
            'WARNING': '⚠️',
            'CRITICAL': '🚨',
            'SUCCESS': '✅'
        }
        icon = icon_map.get(level, '🔔')
        formatted_message = f"{icon} *{title}*\n{message}"
        
        self.logger.info(f"DISPATCH ALERT [{level}]: {title} - {message}")
        
        # 2. Save to DB for Frontend UI fetch
        try:
           self._save_to_db(title, message, level, category)
        except Exception as e:
           self.logger.error(f"Failed saving alert to DB: {e}")
           
        # 3. Send to Telegram
        if self.telegram_enabled and level in ['WARNING', 'CRITICAL', 'SUCCESS']:
            self._send_telegram(formatted_message)
            
    def _save_to_db(self, title, message, level, category):
        """Saves alert to SQLite for the React UI to pull."""
        # Check if table exists, create if not
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS system_alerts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT,
                    message TEXT,
                    level TEXT,
                    category TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    read BOOLEAN DEFAULT 0
                )
            ''')
            
            cursor.execute('''
                INSERT INTO system_alerts (title, message, level, category)
                VALUES (?, ?, ?, ?)
            ''', (title, message, level, category))
            conn.commit()

    def get_unread_alerts(self, limit=10):
        """Fetch unread alerts for the frontend UI."""
        try:
            with self.db.get_connection() as conn:
                conn.row_factory = self.db._dict_factory
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT * FROM system_alerts 
                    ORDER BY timestamp DESC LIMIT ?
                ''', (limit,))
                return cursor.fetchall()
        except Exception as e:
            self.logger.error(f"Error fetching alerts: {e}")
            return []
            
    def mark_all_read(self):
        """Mark all alerts as read."""
        try:
            with self.db.get_connection() as conn:
                cursor = conn.cursor()
                # Create table if it doesn't exist yet to prevent errors
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS system_alerts (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        title TEXT,
                        message TEXT,
                        level TEXT,
                        category TEXT,
                        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                        read BOOLEAN DEFAULT 0
                    )
                ''')
                cursor.execute('UPDATE system_alerts SET read = 1 WHERE read = 0')
                conn.commit()
                return True
        except Exception as e:
            self.logger.error(f"Error marking alerts read: {e}")
            return False

    def _send_telegram(self, message: str):
        """Fires message to Telegram API."""
        url = f"https://api.telegram.org/bot{self.telegram_token}/sendMessage"
        payload = {
            'chat_id': self.telegram_chat_id,
            'text': message,
            'parse_mode': 'Markdown'
        }
        try:
            requests.post(url, json=payload, timeout=5)
        except Exception as e:
            self.logger.error(f"Telegram dispatch failed: {e}")

# --- Alert Condition Checkers ---

    def check_flash_crash(self, btc_price: float, btc_1h_ago: float):
        """Fires if BTC drops > 5% in an hour."""
        drop_pct = ((btc_price - btc_1h_ago) / btc_1h_ago) * 100
        if drop_pct <= -5.0:
            self.dispatch_alert(
                title="Flash Crash Detected",
                message=f"Bitcoin dropped {abs(drop_pct):.1f}% in the last hour! Current Price: ${btc_price:,.2f}.\nRisk engines engaging.",
                level="CRITICAL",
                category="MARKET"
            )

    def check_whale_dump(self, size_usd: float, side: str):
        """Fires on massive orderbook walls/dumps."""
        if size_usd > 10000000: # $10M+
            action = "dumped" if side == 'SELL' else "bought"
            self.dispatch_alert(
                title="Whale Activity Alert",
                message=f"A whale just {action} ${size_usd/1000000:.1f}M worth of crypto.\nExpect immediate volatility.",
                level="WARNING",
                category="WHALE"
            )

    def notification_trade_closed(self, symbol: str, pnl_usd: float, pnl_pct: float):
        """Fires when a trade closes."""
        level = "SUCCESS" if pnl_usd > 0 else "WARNING"
        status = "Profit" if pnl_usd > 0 else "Loss"
        self.dispatch_alert(
            title=f"Trade Closed: {symbol}",
            message=f"Closed position for a {status} of ${pnl_usd:.2f} ({pnl_pct:.2f}%).",
            level=level,
            category="TRADE"
        )
