import requests
import logging
from src.config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, ENABLE_TELEGRAM

logger = logging.getLogger(__name__)

class NotificationManager:
    """
    Handles sending notifications to Telegram.
    """
    def __init__(self, token=TELEGRAM_BOT_TOKEN, chat_id=TELEGRAM_CHAT_ID):
        self.token = token
        self.chat_id = chat_id
        self.enabled = ENABLE_TELEGRAM and bool(token) and bool(chat_id)
        self.last_update_id = 0

    def get_updates(self):
        """Fetches new messages from Telegram."""
        if not self.enabled:
            return []
            
        url = f"https://api.telegram.org/bot{self.token}/getUpdates"
        params = {"offset": self.last_update_id + 1, "timeout": 0}
        
        try:
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            if data.get("ok"):
                updates = data.get("result", [])
                if updates:
                    self.last_update_id = updates[-1]["update_id"]
                return updates
        except Exception as e:
            logger.error(f"Failed to fetch Telegram updates: {e}")
        return []

    def send_message(self, message):
        """Sends a text message to the configured Telegram chat."""
        if not self.enabled:
            return

        url = f"https://api.telegram.org/bot{self.token}/sendMessage"
        payload = {
            "chat_id": self.chat_id,
            "text": message,
            "parse_mode": "Markdown"
        }

        try:
            response = requests.post(url, json=payload, timeout=10)
            response.raise_for_status()
        except Exception as e:
            logger.error(f"Failed to send Telegram message: {e}")

    def notify_trade_entry(self, symbol, side, price, amount, reason):
        """Sends an alert for a new trade entry."""
        emoji = "🚀" if side.upper() == "BUY" else "🔻"
        msg = (
            f"{emoji} *TRADE ENTRY: {symbol}*\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"*Side:* {side.upper()}\n"
            f"*Price:* ${price:,.4f}\n"
            f"*Amount:* {amount:.4f}\n"
            f"*Reason:* {reason}\n"
            f"━━━━━━━━━━━━━━━━━━━━"
        )
        self.send_message(msg)

    def notify_trade_exit(self, symbol, exit_price, pnl, pnl_pct):
        """Sends an alert for a trade exit."""
        emoji = "💰" if pnl > 0 else "🛑"
        msg = (
            f"{emoji} *TRADE EXIT: {symbol}*\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"*Price:* ${exit_price:,.4f}\n"
            f"*PnL:* ${pnl:,.2f} ({pnl_pct:+.2f}%)\n"
            f"━━━━━━━━━━━━━━━━━━━━"
        )
        self.send_message(msg)

    def notify_error(self, error_msg):
        """Sends an alert for a critical system error."""
        msg = f"⚠️ *SYSTEM ERROR*\n\n`{error_msg}`"
        self.send_message(msg)
