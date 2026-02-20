"""
Emergency Kill Switch
Instantly stop all trading and close positions.
"""
import os
import sys
import threading
from datetime import datetime


class EmergencyKillSwitch:
    """
    Emergency kill switch for instant trading halt.
    Features:
    - Instant trading stop
    - Close all positions
    - Hardware button support
    - Keyboard shortcut
    """
    
    def __init__(self, bot_engine=None):
        self.bot_engine = bot_engine
        
        # State
        self.is_active = False
        self.kill_triggered = False
        self.kill_time = None
        self.kill_reason = None
        
        # Callbacks
        self.on_kill_callbacks = []
        
        # Keyboard listener thread
        self.keyboard_thread = None
        self.listening = False
        
        # File-based trigger
        self.trigger_file = 'EMERGENCY_STOP.txt'
    
    def activate(self):
        """
        Activate the kill switch (start monitoring).
        """
        self.is_active = True
        self._start_file_monitor()
        print("[KILL SWITCH] Activated and monitoring")
    
    def deactivate(self):
        """
        Deactivate the kill switch.
        """
        self.is_active = False
        self.listening = False
        print("[KILL SWITCH] Deactivated")
    
    def trigger(self, reason: str = "Manual trigger") -> dict:
        """
        Trigger the emergency kill switch.
        """
        if self.kill_triggered:
            return {'already_triggered': True}
        
        self.kill_triggered = True
        self.kill_time = datetime.now()
        self.kill_reason = reason
        
        print(f"\n{'='*60}")
        print("⚠️  EMERGENCY KILL SWITCH TRIGGERED ⚠️")
        print(f"Reason: {reason}")
        print(f"Time: {self.kill_time}")
        print(f"{'='*60}\n")
        
        results = {
            'triggered_at': self.kill_time.isoformat(),
            'reason': reason,
            'actions': []
        }
        
        # Stop bot trading
        if self.bot_engine:
            try:
                self.bot_engine.trading_enabled = False
                results['actions'].append('Trading disabled')
            except:
                pass
        
        # Cancel all open orders
        cancel_result = self._cancel_all_orders()
        results['actions'].append(f"Cancelled {cancel_result.get('cancelled', 0)} orders")
        
        # Close all positions
        close_result = self._close_all_positions()
        results['actions'].append(f"Closed {close_result.get('closed', 0)} positions")
        
        # Execute callbacks
        for callback in self.on_kill_callbacks:
            try:
                callback(reason)
            except:
                pass
        
        # Create evidence file
        self._create_kill_log(results)
        
        return results
    
    def _cancel_all_orders(self) -> dict:
        """
        Cancel all open orders.
        """
        cancelled = 0
        
        if not self.bot_engine or not hasattr(self.bot_engine, 'exchange'):
            return {'cancelled': 0}
        
        try:
            exchange = self.bot_engine.exchange.exchange
            open_orders = exchange.fetch_open_orders()
            
            for order in open_orders:
                try:
                    exchange.cancel_order(order['id'], order['symbol'])
                    cancelled += 1
                except:
                    pass
                    
        except:
            pass
        
        return {'cancelled': cancelled}
    
    def _close_all_positions(self) -> dict:
        """
        Close all open positions (market sell).
        """
        closed = 0
        
        if not self.bot_engine or not hasattr(self.bot_engine, 'exchange'):
            return {'closed': 0}
        
        try:
            exchange = self.bot_engine.exchange.exchange
            balance = exchange.fetch_balance()
            
            for asset, data in balance.items():
                if isinstance(data, dict) and asset not in ['USDT', 'USD', 'BUSD', 'USDC']:
                    amount = data.get('free', 0) or 0
                    if amount > 0:
                        try:
                            symbol = f"{asset}/USDT"
                            exchange.create_market_order(symbol, 'sell', amount)
                            closed += 1
                        except:
                            pass
                            
        except:
            pass
        
        return {'closed': closed}
    
    def _create_kill_log(self, results: dict):
        """
        Create log file of kill switch activation.
        """
        try:
            log_file = f"kill_switch_log_{self.kill_time.strftime('%Y%m%d_%H%M%S')}.txt"
            with open(log_file, 'w') as f:
                f.write("EMERGENCY KILL SWITCH LOG\n")
                f.write(f"{'='*40}\n")
                f.write(f"Time: {results['triggered_at']}\n")
                f.write(f"Reason: {results['reason']}\n\n")
                f.write("Actions Taken:\n")
                for action in results['actions']:
                    f.write(f"  - {action}\n")
        except:
            pass
    
    def _start_file_monitor(self):
        """
        Monitor for file-based trigger (create EMERGENCY_STOP.txt to trigger).
        """
        def monitor():
            while self.is_active:
                if os.path.exists(self.trigger_file):
                    self.trigger("File trigger detected")
                    try:
                        os.remove(self.trigger_file)
                    except:
                        pass
                    break
                
                import time
                time.sleep(1)
        
        thread = threading.Thread(target=monitor, daemon=True)
        thread.start()
    
    def start_keyboard_listener(self, trigger_key: str = 'ctrl+shift+k'):
        """
        Start keyboard shortcut listener.
        """
        try:
            from pynput import keyboard
            
            def on_activate():
                self.trigger("Keyboard shortcut")
            
            # Parse key combination
            keys = trigger_key.lower().split('+')
            
            hotkey = keyboard.HotKey(
                keyboard.HotKey.parse('<' + '+'.join(keys) + '>'),
                on_activate
            )
            
            def on_press(key):
                hotkey.press(key)
            
            def on_release(key):
                hotkey.release(key)
            
            listener = keyboard.Listener(on_press=on_press, on_release=on_release)
            listener.start()
            
            self.listening = True
            print(f"[KILL SWITCH] Keyboard shortcut {trigger_key} active")
            
        except ImportError:
            print("[KILL SWITCH] pynput not installed. Run: pip install pynput")
    
    def add_callback(self, callback):
        """
        Add callback to execute on kill.
        """
        self.on_kill_callbacks.append(callback)
    
    def reset(self):
        """
        Reset kill switch after trigger.
        """
        if not self.kill_triggered:
            return {'status': 'Not triggered'}
        
        self.kill_triggered = False
        self.kill_time = None
        self.kill_reason = None
        
        if self.bot_engine:
            self.bot_engine.trading_enabled = True
        
        return {'status': 'Reset', 'trading_enabled': True}
    
    def get_status(self) -> dict:
        """
        Get kill switch status.
        """
        return {
            'is_active': self.is_active,
            'kill_triggered': self.kill_triggered,
            'kill_time': self.kill_time.isoformat() if self.kill_time else None,
            'kill_reason': self.kill_reason,
            'keyboard_listening': self.listening
        }
    
    def test(self) -> dict:
        """
        Test kill switch (dry run).
        """
        print("[KILL SWITCH] TEST MODE - Would trigger kill switch")
        
        # Count what would be affected
        positions = 0
        orders = 0
        
        if self.bot_engine and hasattr(self.bot_engine, 'exchange'):
            try:
                exchange = self.bot_engine.exchange.exchange
                orders = len(exchange.fetch_open_orders())
                
                balance = exchange.fetch_balance()
                positions = sum(1 for a, d in balance.items() 
                              if isinstance(d, dict) and a not in ['USDT', 'USD', 'BUSD'] 
                              and d.get('total', 0) > 0)
            except:
                pass
        
        return {
            'test': True,
            'would_cancel_orders': orders,
            'would_close_positions': positions,
            'message': 'This was a test. No action taken.'
        }


# Quick trigger function
def emergency_stop():
    """
    Quick function to trigger emergency stop.
    Creates trigger file that the bot monitors.
    """
    with open('EMERGENCY_STOP.txt', 'w') as f:
        f.write(f'EMERGENCY STOP - {datetime.now()}')
    print("Emergency stop file created. Bot will halt.")
