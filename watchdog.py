"""
Watchdog & Auto-Healer
Ensures the bot stays online 24/7.
"""
import time
import subprocess
import sys
import os
from datetime import datetime

class Watchdog:
    """
    Monitors the main bot process and restarts it if it crashes.
    """
    def __init__(self, script_path="src/bot_runner.py"):
        self.script_path = script_path
        self.max_restarts = 10
        self.restart_window = 3600  # 1 hour
        self.restarts = []
        self.bot_process = None

    def start(self):
        print(f"[WATCHDOG] Starting Sentinel for {self.script_path}...")
        
        while True:
            try:
                # Cleanup restart history older than window
                now = time.time()
                self.restarts = [t for t in self.restarts if now - t < self.restart_window]

                if len(self.restarts) > self.max_restarts:
                    print(f"[{datetime.now()}] CRITICAL: Too many restarts ({len(self.restarts)}). Waiting 10m...")
                    time.sleep(600)
                    self.restarts = []

                print(f"[{datetime.now()}] Launching bot...")
                
                # Check if script needs to be run as module or file
                # If script_path is inside src, we might want to run from root
                
                # Using sys.executable to use the same python interpreter
                cmd = [sys.executable, "-m", "src.main"] 
                
                self.bot_process = subprocess.Popen(
                    cmd,
                    cwd=os.getcwd(),
                    stderr=subprocess.PIPE,
                    stdout=sys.stdout 
                )
                
                # Wait for it to finish (or crash)
                _, stderr = self.bot_process.communicate()
                return_code = self.bot_process.returncode

                if return_code != 0:
                    print(f"[{datetime.now()}] Bot crashed with code {return_code}")
                    if stderr:
                        print(f"Error: {stderr.decode()}")
                    
                    self.restarts.append(time.time())
                    print("Restarting in 5 seconds...")
                    time.sleep(5)
                else:
                    print(f"[{datetime.now()}] Bot stopped gracefully.")
                    break

            except KeyboardInterrupt:
                print("\n[WATCHDOG] Stopping...")
                if self.bot_process:
                    self.bot_process.terminate()
                sys.exit(0)
            except Exception as e:
                print(f"[WATCHDOG] Error: {e}")
                time.sleep(5)

if __name__ == "__main__":
    # Create src/bot_runner.py if it doesn't exist?
    # Actually, we should point to src.main or similar.
    # The command used is `python -m src.main`
    
    watchdog = Watchdog()
    watchdog.start()
