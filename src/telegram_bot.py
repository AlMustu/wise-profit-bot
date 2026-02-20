"""
Telegram Bot Interface
Control and monitor the trading bot via Telegram commands.
"""
import asyncio
from telegram import Update, Bot
from telegram.ext import Application, CommandHandler, ContextTypes
from src.config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID


class TelegramBotInterface:
    """
    Telegram bot for controlling and monitoring the trading bot.
    
    Commands:
    /status - Get bot status
    /balance - Get current balance
    /positions - List open positions
    /pause - Pause trading
    /resume - Resume trading
    /close <symbol> - Close position
    /pnl - Get P&L summary
    """
    
    def __init__(self, bot_engine=None):
        self.token = TELEGRAM_BOT_TOKEN
        self.chat_id = TELEGRAM_CHAT_ID
        self.bot_engine = bot_engine
        self.is_paused = False
        self.app = None
        
        # Simple bot for sending messages
        if self.token:
            self.bot = Bot(token=self.token)
        else:
            self.bot = None
    
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """
        Handle /start command.
        """
        await update.message.reply_text(
            "🤖 Crypto Trading Bot\n\n"
            "Commands:\n"
            "/status - Bot status\n"
            "/balance - Current balance\n"
            "/positions - Open positions\n"
            "/pnl - P&L summary\n"
            "/pause - Pause trading\n"
            "/resume - Resume trading\n"
            "/help - Show this message"
        )
    
    async def status(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """
        Handle /status command.
        """
        status = "⏸️ PAUSED" if self.is_paused else "✅ RUNNING"
        
        message = f"📊 Bot Status: {status}\n\n"
        
        if self.bot_engine:
            try:
                risk = self.bot_engine.risk_dash.get_risk_score()
                message += f"Risk Score: {risk['score']}/100 ({risk['level']})\n"
            except:
                pass
        
        await update.message.reply_text(message)
    
    async def balance(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """
        Handle /balance command.
        """
        if not self.bot_engine:
            await update.message.reply_text("Bot engine not connected")
            return
        
        try:
            bal = self.bot_engine.exchange.fetch_balance()
            usdt = bal.get('USDT', {}).get('free', 0) or 0
            
            message = f"💰 Balance\n\n"
            message += f"USDT: ${usdt:,.2f}\n"
            
            # Add other significant balances
            for asset in ['BTC', 'ETH', 'SOL']:
                amount = bal.get(asset, {}).get('total', 0) or 0
                if amount > 0:
                    message += f"{asset}: {amount:.6f}\n"
            
            await update.message.reply_text(message)
        except Exception as e:
            await update.message.reply_text(f"Error: {e}")
    
    async def positions(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """
        Handle /positions command.
        """
        if not self.bot_engine:
            await update.message.reply_text("Bot engine not connected")
            return
        
        try:
            trades = self.bot_engine.db.get_all_trades()
            open_trades = [t for t in trades if t['status'] == 'OPEN']
            
            if not open_trades:
                await update.message.reply_text("📭 No open positions")
                return
            
            message = f"📈 Open Positions ({len(open_trades)})\n\n"
            
            for trade in open_trades[:10]:
                symbol = trade['symbol']
                entry = trade['entry_price']
                amount = trade['amount']
                
                # Get current price
                try:
                    ticker = self.bot_engine.exchange.exchange.fetch_ticker(symbol)
                    current = ticker['last']
                    pnl_pct = (current - entry) / entry * 100
                    emoji = "🟢" if pnl_pct > 0 else "🔴"
                    message += f"{emoji} {symbol}: {pnl_pct:+.1f}%\n"
                except:
                    message += f"• {symbol}: ${entry:.4f}\n"
            
            await update.message.reply_text(message)
        except Exception as e:
            await update.message.reply_text(f"Error: {e}")
    
    async def pnl(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """
        Handle /pnl command.
        """
        if not self.bot_engine:
            await update.message.reply_text("Bot engine not connected")
            return
        
        try:
            trades = self.bot_engine.db.get_all_trades()
            closed = [t for t in trades if t['status'] == 'CLOSED']
            
            if not closed:
                await update.message.reply_text("📭 No closed trades yet")
                return
            
            total_pnl = sum(t.get('pnl', 0) for t in closed)
            wins = sum(1 for t in closed if t.get('pnl', 0) > 0)
            losses = len(closed) - wins
            win_rate = wins / len(closed) * 100 if closed else 0
            
            emoji = "📈" if total_pnl > 0 else "📉"
            
            message = f"{emoji} P&L Summary\n\n"
            message += f"Total P&L: ${total_pnl:+,.2f}\n"
            message += f"Trades: {len(closed)}\n"
            message += f"Win Rate: {win_rate:.1f}%\n"
            message += f"Wins: {wins} | Losses: {losses}"
            
            await update.message.reply_text(message)
        except Exception as e:
            await update.message.reply_text(f"Error: {e}")
    
    async def pause(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """
        Handle /pause command.
        """
        self.is_paused = True
        await update.message.reply_text("⏸️ Trading paused")
    
    async def resume(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """
        Handle /resume command.
        """
        self.is_paused = False
        await update.message.reply_text("▶️ Trading resumed")
    
    async def close_position(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """
        Handle /close <symbol> command.
        """
        if not context.args:
            await update.message.reply_text("Usage: /close BTC/USDT")
            return
        
        symbol = context.args[0].upper()
        if '/' not in symbol:
            symbol = f"{symbol}/USDT"
        
        await update.message.reply_text(f"🔄 Closing {symbol}... (Manual close required)")
    
    async def help_cmd(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """
        Handle /help command.
        """
        await self.start(update, context)
    
    def send_alert(self, message: str):
        """
        Send alert message to configured chat.
        """
        if not self.bot or not self.chat_id:
            print(f"[TELEGRAM] No bot configured: {message}")
            return
        
        try:
            asyncio.run(self.bot.send_message(
                chat_id=self.chat_id,
                text=message,
                parse_mode='HTML'
            ))
        except Exception as e:
            print(f"[TELEGRAM] Error sending: {e}")
    
    def send_trade_alert(self, symbol: str, side: str, price: float, reason: str):
        """
        Send trade execution alert.
        """
        emoji = "🟢" if side == "BUY" else "🔴"
        message = f"{emoji} <b>{side} {symbol}</b>\n"
        message += f"Price: ${price:,.4f}\n"
        message += f"Reason: {reason}"
        
        self.send_alert(message)
    
    def send_pnl_alert(self, symbol: str, pnl: float, pnl_pct: float):
        """
        Send P&L alert when trade closes.
        """
        emoji = "💰" if pnl > 0 else "💸"
        message = f"{emoji} <b>Trade Closed: {symbol}</b>\n"
        message += f"P&L: ${pnl:+,.2f} ({pnl_pct:+.1f}%)"
        
        self.send_alert(message)
    
    def run(self):
        """
        Start the Telegram bot (blocking).
        """
        if not self.token:
            print("[TELEGRAM] No token configured")
            return
        
        self.app = Application.builder().token(self.token).build()
        
        # Add handlers
        self.app.add_handler(CommandHandler("start", self.start))
        self.app.add_handler(CommandHandler("status", self.status))
        self.app.add_handler(CommandHandler("balance", self.balance))
        self.app.add_handler(CommandHandler("positions", self.positions))
        self.app.add_handler(CommandHandler("pnl", self.pnl))
        self.app.add_handler(CommandHandler("pause", self.pause))
        self.app.add_handler(CommandHandler("resume", self.resume))
        self.app.add_handler(CommandHandler("close", self.close_position))
        self.app.add_handler(CommandHandler("help", self.help_cmd))
        
        print("[TELEGRAM] Bot started")
        self.app.run_polling()


# Simpler notification-only interface (no polling needed)
class TelegramNotifier:
    """
    Simple Telegram notifier for sending alerts only.
    Use this if you don't need interactive commands.
    """
    
    def __init__(self):
        self.token = TELEGRAM_BOT_TOKEN
        self.chat_id = TELEGRAM_CHAT_ID
    
    def send(self, message: str):
        """
        Send a message via Telegram.
        """
        if not self.token or not self.chat_id:
            return
        
        import requests
        
        url = f"https://api.telegram.org/bot{self.token}/sendMessage"
        data = {
            'chat_id': self.chat_id,
            'text': message,
            'parse_mode': 'HTML'
        }
        
        try:
            requests.post(url, data=data, timeout=5)
        except Exception as e:
            print(f"[TELEGRAM] Error: {e}")
    
    def trade_entry(self, symbol: str, side: str, price: float, amount: float):
        """
        Notify trade entry.
        """
        msg = f"🔔 <b>TRADE {side}</b>\n"
        msg += f"Symbol: {symbol}\n"
        msg += f"Price: ${price:,.4f}\n"
        msg += f"Amount: {amount:.6f}"
        self.send(msg)
    
    def trade_exit(self, symbol: str, pnl: float, reason: str):
        """
        Notify trade exit.
        """
        emoji = "✅" if pnl > 0 else "❌"
        msg = f"{emoji} <b>TRADE CLOSED</b>\n"
        msg += f"Symbol: {symbol}\n"
        msg += f"P&L: ${pnl:+,.2f}\n"
        msg += f"Reason: {reason}"
        self.send(msg)
    
    def daily_summary(self, total_pnl: float, trades: int, win_rate: float):
        """
        Send daily summary.
        """
        emoji = "📈" if total_pnl > 0 else "📉"
        msg = f"{emoji} <b>Daily Summary</b>\n"
        msg += f"P&L: ${total_pnl:+,.2f}\n"
        msg += f"Trades: {trades}\n"
        msg += f"Win Rate: {win_rate:.1f}%"
        self.send(msg)
