"""
Copy Trading / Signal Broadcasting
Broadcast signals to followers or Telegram channels.
"""
import json
import requests
from datetime import datetime
from typing import List
from src.config import TELEGRAM_BOT_TOKEN


class CopyTradingManager:
    """
    Manages copy trading and signal broadcasting.
    Features:
    - Master account signals to followers
    - Telegram channel broadcasting
    - Performance tracking per follower
    """
    
    def __init__(self):
        self.telegram_token = TELEGRAM_BOT_TOKEN
        
        # Follower accounts
        self.followers: List[dict] = []
        
        # Signal history
        self.signals_sent: List[dict] = []
        
        # Telegram channels for broadcasting
        self.broadcast_channels: List[str] = []
        
        # Settings
        self.auto_broadcast = True
        self.min_confidence = 0.6  # Only broadcast high-confidence signals
    
    def add_follower(self, follower_id: str, name: str, copy_pct: float = 1.0):
        """
        Add a follower account.
        """
        self.followers.append({
            'id': follower_id,
            'name': name,
            'copy_pct': copy_pct,  # Percentage of master position to copy
            'enabled': True,
            'total_copied': 0,
            'pnl': 0
        })
    
    def add_broadcast_channel(self, channel_id: str):
        """
        Add a Telegram channel for broadcasting.
        """
        self.broadcast_channels.append(channel_id)
    
    def broadcast_signal(self, signal: dict) -> dict:
        """
        Broadcast a trading signal.
        """
        # Format signal message
        emoji = "🟢" if signal.get('type') == 'BUY' else "🔴"
        confidence = signal.get('confidence', 0)
        
        if confidence < self.min_confidence:
            return {'status': 'SKIPPED', 'reason': 'Low confidence'}
        
        message = f"""
{emoji} <b>SIGNAL: {signal.get('type', 'BUY')}</b>

📊 <b>Symbol:</b> {signal.get('symbol', 'N/A')}
💰 <b>Entry:</b> ${signal.get('price', 0):,.4f}
🎯 <b>Take Profit:</b> ${signal.get('tp', 0):,.4f}
🛑 <b>Stop Loss:</b> ${signal.get('sl', 0):,.4f}

📈 <b>Confidence:</b> {confidence:.0%}
📝 <b>Reason:</b> {signal.get('reason', 'Technical Analysis')}

⏰ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
        
        # Send to all channels
        results = []
        for channel in self.broadcast_channels:
            result = self._send_telegram(channel, message)
            results.append(result)
        
        # Record signal
        self.signals_sent.append({
            'signal': signal,
            'timestamp': datetime.now().isoformat(),
            'channels': len(self.broadcast_channels)
        })
        
        return {
            'status': 'BROADCAST',
            'channels': len(self.broadcast_channels),
            'results': results
        }
    
    def _send_telegram(self, chat_id: str, message: str) -> dict:
        """
        Send message to Telegram.
        """
        if not self.telegram_token:
            return {'error': 'No token configured'}
        
        try:
            url = f"https://api.telegram.org/bot{self.telegram_token}/sendMessage"
            data = {
                'chat_id': chat_id,
                'text': message,
                'parse_mode': 'HTML'
            }
            response = requests.post(url, data=data, timeout=5)
            return {'success': response.status_code == 200}
        except Exception as e:
            return {'error': str(e)}
    
    def copy_to_followers(self, symbol: str, side: str, amount: float, 
                          multi_account_manager) -> List[dict]:
        """
        Copy trade to all follower accounts.
        """
        results = []
        
        for follower in self.followers:
            if not follower['enabled']:
                continue
            
            # Calculate follower amount
            follower_amount = amount * follower['copy_pct']
            
            try:
                # Execute on follower account
                result = multi_account_manager.execute_on_account(
                    follower['id'], symbol, side, follower_amount
                )
                
                follower['total_copied'] += 1
                results.append({
                    'follower': follower['name'],
                    'result': result
                })
                
            except Exception as e:
                results.append({
                    'follower': follower['name'],
                    'error': str(e)
                })
        
        return results
    
    def update_follower_pnl(self, follower_id: str, pnl: float):
        """
        Update follower's P&L.
        """
        for follower in self.followers:
            if follower['id'] == follower_id:
                follower['pnl'] += pnl
                break
    
    def get_signal_history(self, limit: int = 50) -> List[dict]:
        """
        Get recent signal history.
        """
        return self.signals_sent[-limit:]
    
    def get_follower_stats(self) -> List[dict]:
        """
        Get performance stats for all followers.
        """
        return [{
            'id': f['id'],
            'name': f['name'],
            'enabled': f['enabled'],
            'trades_copied': f['total_copied'],
            'pnl': round(f['pnl'], 2),
            'copy_percentage': f"{f['copy_pct']*100}%"
        } for f in self.followers]
    
    def format_trade_update(self, trade: dict) -> str:
        """
        Format trade update message.
        """
        pnl = trade.get('pnl', 0)
        emoji = "✅" if pnl > 0 else "❌"
        
        return f"""
{emoji} <b>TRADE CLOSED</b>

📊 <b>Symbol:</b> {trade.get('symbol', 'N/A')}
💵 <b>Entry:</b> ${trade.get('entry_price', 0):,.4f}
💵 <b>Exit:</b> ${trade.get('exit_price', 0):,.4f}
📈 <b>P&L:</b> ${pnl:+,.2f}

⏰ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
    
    def broadcast_trade_result(self, trade: dict):
        """
        Broadcast trade result to channels.
        """
        message = self.format_trade_update(trade)
        
        for channel in self.broadcast_channels:
            self._send_telegram(channel, message)
