"""
Self-Healing & Auto-Recovery System
Ensures the bot runs 24/7 with automatic crash recovery and failover.
"""
import os
import sys
import time
import signal
import subprocess
import threading
from datetime import datetime, timedelta
import traceback


class SelfHealingManager:
    """
    Self-healing system that ensures continuous bot operation.
    Features:
    - Auto-restart on crash
    - API reconnection
    - Exchange failover
    - Health monitoring
    """
    
    def __init__(self, bot_engine=None):
        self.bot_engine = bot_engine
        self.is_running = True
        self.restart_count = 0
        self.max_restarts = 10
        self.last_restart = None
        self.health_check_interval = 60  # seconds
        
        # Failover exchanges
        self.exchanges = ['binance', 'kucoin', 'bybit']
        self.current_exchange_idx = 0
        
        # Error tracking
        self.error_log = []
        self.consecutive_errors = 0
        self.max_consecutive_errors = 5
        
        # Heartbeat
        self.last_heartbeat = datetime.now()
        self.heartbeat_timeout = 300  # 5 minutes
        self._max_restart_alerted = False  # Suppress spam after max restarts
    
    def start_watchdog(self):
        """
        Start the watchdog thread that monitors bot health.
        """
        watchdog = threading.Thread(target=self._watchdog_loop, daemon=True)
        watchdog.start()
        print("[SELF-HEAL] Watchdog started")
    
    def _watchdog_loop(self):
        """
        Continuous health check loop.
        """
        while self.is_running:
            try:
                self._check_health()
                time.sleep(self.health_check_interval)
            except Exception as e:
                print(f"[SELF-HEAL] Watchdog error: {e}")
    
    def _check_health(self):
        """
        Check bot health and take action if needed.
        """
        # Check heartbeat file first (loose coupling support)
        try:
            if os.path.exists("heartbeat.lock"):
                file_mtime = datetime.fromtimestamp(os.path.getmtime("heartbeat.lock"))
                if file_mtime > self.last_heartbeat:
                    self.last_heartbeat = file_mtime
        except Exception:
            pass

        # Check heartbeat
        time_since_heartbeat = (datetime.now() - self.last_heartbeat).total_seconds()
        
        if time_since_heartbeat > self.heartbeat_timeout:
            # Don't spam if max restarts already alerted
            if not self._max_restart_alerted:
                print(f"[SELF-HEAL] Heartbeat timeout ({time_since_heartbeat:.1f}s)")
                self._trigger_recovery("Heartbeat timeout")
        
        # Check exchange connection
        if self.bot_engine:
            try:
                self.bot_engine.exchange.exchange.fetch_ticker('BTC/USDT')
                self.consecutive_errors = 0
            except Exception as e:
                self.consecutive_errors += 1
                print(f"[SELF-HEAL] Exchange error: {e}")
                
                if self.consecutive_errors >= self.max_consecutive_errors:
                    self._trigger_failover()
    
    def heartbeat(self):
        """
        Call this regularly from the main loop to indicate bot is alive.
        """
        self.last_heartbeat = datetime.now()
    
    def _trigger_recovery(self, reason: str):
        """
        Attempt to recover from an error.
        """
        self.error_log.append({
            'time': datetime.now().isoformat(),
            'reason': reason
        })
        
        # Check restart limit
        if self.restart_count >= self.max_restarts:
            # Check if we've had time to cool down (1 hour)
            if self.last_restart and (datetime.now() - self.last_restart) > timedelta(hours=1):
                self.restart_count = 0  # Reset after cooldown
                self._max_restart_alerted = False
                print("[SELF-HEAL] Cooldown period passed. Restart counter reset.")
            elif not self._max_restart_alerted:
                # Only alert ONCE, not every health check
                print("[SELF-HEAL] Max restarts reached. Manual intervention required.")
                self._send_critical_alert("Max restarts reached!")
                self._max_restart_alerted = True
                return
            else:
                return  # Already alerted, stay silent
        
        print(f"[SELF-HEAL] Triggering recovery: {reason}")
        self.restart_count += 1
        self.last_restart = datetime.now()
        
        # Try to reconnect
        try:
            if self.bot_engine:
                self.bot_engine.exchange.reconnect()
                print("[SELF-HEAL] Reconnection successful")
                self.consecutive_errors = 0
                self.last_heartbeat = datetime.now()  # Reset heartbeat on successful reconnect
        except Exception as e:
            print(f"[SELF-HEAL] Reconnection failed: {e}")
            self._trigger_failover()
    
    def _trigger_failover(self):
        """
        Switch to backup exchange.
        """
        self.current_exchange_idx = (self.current_exchange_idx + 1) % len(self.exchanges)
        new_exchange = self.exchanges[self.current_exchange_idx]
        
        print(f"[SELF-HEAL] Failing over to {new_exchange}")
        
        try:
            if self.bot_engine:
                self.bot_engine.exchange = self.bot_engine.exchange.__class__(new_exchange)
                print(f"[SELF-HEAL] Failover to {new_exchange} successful")
                self.consecutive_errors = 0
        except Exception as e:
            print(f"[SELF-HEAL] Failover failed: {e}")
    
    def _send_critical_alert(self, message: str):
        """
        Send critical alert via all channels.
        """
        try:
            from src.telegram_bot import TelegramNotifier
            notifier = TelegramNotifier()
            notifier.send(f"🚨 CRITICAL: {message}")
        except:
            pass
        
        print(f"🚨 CRITICAL ALERT: {message}")
    
    def wrap_function(self, func):
        """
        Decorator to wrap functions with auto-recovery.
        """
        def wrapper(*args, **kwargs):
            try:
                result = func(*args, **kwargs)
                self.heartbeat()
                return result
            except KeyboardInterrupt:
                raise
            except Exception as e:
                print(f"[SELF-HEAL] Error in {func.__name__}: {e}")
                traceback.print_exc()
                self._trigger_recovery(str(e))
                return None
        return wrapper
    
    def get_status(self) -> dict:
        """
        Get self-healing system status.
        """
        return {
            'is_running': self.is_running,
            'restart_count': self.restart_count,
            'consecutive_errors': self.consecutive_errors,
            'current_exchange': self.exchanges[self.current_exchange_idx],
            'last_heartbeat': self.last_heartbeat.isoformat(),
            'uptime_seconds': (datetime.now() - self.last_heartbeat).total_seconds() if self.last_restart else 0,
            'error_count': len(self.error_log)
        }


class ProcessManager:
    """
    Manages the bot process for auto-restart on crash.
    """
    
    def __init__(self, script_path: str = 'main.py'):
        self.script_path = script_path
        self.process = None
        self.should_run = True
        self.restart_delay = 10  # seconds
    
    def start(self):
        """
        Start the bot process with auto-restart.
        """
        while self.should_run:
            try:
                print(f"[PROCESS] Starting {self.script_path}...")
                self.process = subprocess.Popen(
                    [sys.executable, self.script_path],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT
                )
                
                # Wait for process to complete
                self.process.wait()
                
                if self.process.returncode != 0:
                    print(f"[PROCESS] Bot exited with code {self.process.returncode}")
                    print(f"[PROCESS] Restarting in {self.restart_delay}s...")
                    time.sleep(self.restart_delay)
                else:
                    print("[PROCESS] Bot exited normally")
                    break
                    
            except KeyboardInterrupt:
                print("[PROCESS] Shutting down...")
                self.should_run = False
                if self.process:
                    self.process.terminate()
                break
            except Exception as e:
                print(f"[PROCESS] Error: {e}")
                time.sleep(self.restart_delay)
    
    def stop(self):
        """
        Stop the bot process.
        """
        self.should_run = False
        if self.process:
            self.process.terminate()


def create_watchdog_script():
    """
    Create a standalone watchdog script.
    """
    script = '''
import subprocess
import time
import sys

def main():
    while True:
        print("[WATCHDOG] Starting bot...")
        process = subprocess.Popen([sys.executable, 'main.py'])
        process.wait()
        
        if process.returncode == 0:
            print("[WATCHDOG] Bot exited normally")
            break
        else:
            print(f"[WATCHDOG] Bot crashed (code {process.returncode}). Restarting in 10s...")
            time.sleep(10)

if __name__ == '__main__':
    main()
'''
    
    with open('watchdog.py', 'w') as f:
        f.write(script)
    
    print("[SELF-HEAL] Created watchdog.py - run this for auto-restart")
