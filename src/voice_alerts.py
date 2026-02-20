"""
Voice Alerts (Text-to-Speech)
Speak trade alerts and notifications aloud.
"""
import os
import threading
from datetime import datetime


class VoiceAlerter:
    """
    Provides voice alerts for trading events.
    Features:
    - Trade entry/exit announcements
    - Hourly P&L updates
    - Critical error warnings
    """
    
    def __init__(self):
        self.enabled = True
        self.volume = 1.0  # 0.0 to 1.0
        
        # TTS engine
        self.engine = None
        self._init_engine()
        
        # Alert settings
        self.speak_trades = True
        self.speak_pnl = True
        self.speak_errors = True
        self.hourly_updates = True
    
    def _init_engine(self):
        """
        Initialize TTS engine.
        """
        try:
            import pyttsx3
            self.engine = pyttsx3.init()
            self.engine.setProperty('rate', 150)  # Speed
            self.engine.setProperty('volume', self.volume)
            print("[VOICE] TTS engine initialized")
        except ImportError:
            print("[VOICE] pyttsx3 not installed. Run: pip install pyttsx3")
            self.engine = None
        except Exception as e:
            print(f"[VOICE] Error initializing TTS: {e}")
            self.engine = None
    
    def speak(self, text: str, async_mode: bool = True):
        """
        Speak text aloud.
        """
        if not self.enabled or not self.engine:
            print(f"[VOICE] Would say: {text}")
            return
        
        if async_mode:
            thread = threading.Thread(target=self._speak_sync, args=(text,))
            thread.daemon = True
            thread.start()
        else:
            self._speak_sync(text)
    
    def _speak_sync(self, text: str):
        """
        Speak synchronously.
        """
        try:
            self.engine.say(text)
            self.engine.runAndWait()
        except Exception as e:
            print(f"[VOICE] Error speaking: {e}")
    
    def trade_entry(self, symbol: str, side: str, price: float, amount: float):
        """
        Announce trade entry.
        """
        if not self.speak_trades:
            return
        
        # Format symbol for speech
        base = symbol.split('/')[0]
        
        text = f"{side} {base} at {price:.2f} dollars"
        self.speak(text)
    
    def trade_exit(self, symbol: str, pnl: float, pnl_pct: float):
        """
        Announce trade exit.
        """
        if not self.speak_trades:
            return
        
        base = symbol.split('/')[0]
        
        if pnl > 0:
            text = f"Closed {base} with profit of {pnl:.2f} dollars, {pnl_pct:.1f} percent"
        else:
            text = f"Closed {base} with loss of {abs(pnl):.2f} dollars"
        
        self.speak(text)
    
    def hourly_pnl(self, total_pnl: float, open_positions: int):
        """
        Hourly P&L announcement.
        """
        if not self.speak_pnl:
            return
        
        hour = datetime.now().strftime('%I %p')
        
        if total_pnl > 0:
            text = f"Hourly update at {hour}. Total profit: {total_pnl:.2f} dollars. {open_positions} open positions."
        else:
            text = f"Hourly update at {hour}. Total loss: {abs(total_pnl):.2f} dollars. {open_positions} open positions."
        
        self.speak(text)
    
    def daily_summary(self, daily_pnl: float, trades: int, win_rate: float):
        """
        Daily summary announcement.
        """
        if not self.speak_pnl:
            return
        
        if daily_pnl > 0:
            text = f"Daily summary. Profit: {daily_pnl:.2f} dollars from {trades} trades. Win rate: {win_rate:.0f} percent."
        else:
            text = f"Daily summary. Loss: {abs(daily_pnl):.2f} dollars from {trades} trades. Win rate: {win_rate:.0f} percent."
        
        self.speak(text)
    
    def critical_alert(self, message: str):
        """
        Critical alert (spoken immediately).
        """
        if not self.speak_errors:
            return
        
        text = f"Critical alert! {message}"
        self.speak(text, async_mode=False)
    
    def market_update(self, btc_price: float, btc_change: float):
        """
        Market update announcement.
        """
        direction = "up" if btc_change > 0 else "down"
        text = f"Bitcoin is {direction} {abs(btc_change):.1f} percent, now at {btc_price:.0f} dollars"
        self.speak(text)
    
    def signal_detected(self, symbol: str, signal_type: str, confidence: float):
        """
        Announce signal detection.
        """
        base = symbol.split('/')[0]
        text = f"{signal_type} signal for {base} with {confidence:.0f} percent confidence"
        self.speak(text)
    
    def risk_warning(self, risk_type: str, value: float):
        """
        Risk warning announcement.
        """
        if not self.speak_errors:
            return
        
        text = f"Risk warning! {risk_type}: {value:.1f} percent"
        self.speak(text)
    
    def set_volume(self, volume: float):
        """
        Set voice volume (0.0 to 1.0).
        """
        self.volume = max(0, min(1, volume))
        if self.engine:
            self.engine.setProperty('volume', self.volume)
    
    def set_speed(self, rate: int):
        """
        Set speech rate (words per minute).
        """
        if self.engine:
            self.engine.setProperty('rate', rate)
    
    def test(self):
        """
        Test voice alerts.
        """
        self.speak("Voice alerts are working correctly.")
    
    def get_status(self) -> dict:
        """
        Get voice alert status.
        """
        return {
            'enabled': self.enabled,
            'engine_ready': self.engine is not None,
            'volume': self.volume,
            'speak_trades': self.speak_trades,
            'speak_pnl': self.speak_pnl,
            'speak_errors': self.speak_errors
        }


# Alternative: Windows native SAPI
class WindowsVoice:
    """
    Windows-specific TTS using SAPI.
    """
    
    def __init__(self):
        self.enabled = os.name == 'nt'
    
    def speak(self, text: str):
        """
        Speak using Windows SAPI.
        """
        if not self.enabled:
            return
        
        try:
            import win32com.client
            speaker = win32com.client.Dispatch("SAPI.SpVoice")
            speaker.Speak(text)
        except:
            pass


# Alternative: Cross-platform using gTTS
# GTTSVoice class removed due to playsound incompatibility on Python 3.13
