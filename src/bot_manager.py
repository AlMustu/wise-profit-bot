import threading
import time

class BotManager:
    """
    Manages multiple bot instances, one for each authenticated user.
    Handles lifecycle (start/stop) and health monitoring.
    """
    def __init__(self):
        self._bots = {} # { uid: {"bot": BotEngine_instance, "thread": trading_thread, "last_active": timestamp} }
        self._lock = threading.Lock()
        
        # Start the background culling thread
        self._monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True, name="BotManagerMonitor")
        self._monitor_thread.start()
        
    def _monitor_loop(self):
        """Periodically checks bot health and removes stale/idle bots to free memory."""
        while True:
            time.sleep(60 * 5) # Check every 5 minutes
            now = time.time()
            with self._lock:
                uids_to_remove = []
                for uid, bot_info in self._bots.items():
                    # If a bot hasn't been accessed in 2 hours, we stop it and remove it
                    if now - bot_info.get('last_active', now) > (2 * 60 * 60):
                        print(f"[BotManager] User {uid}'s bot has been idle for 2 hours. Stopping to free memory.")
                        self._stop_bot_internal(uid)
                        uids_to_remove.append(uid)
                        
                for uid in uids_to_remove:
                    del self._bots[uid]

    def get_bot(self, uid):
        """Retrieve an existing bot instance and update its last_active timestamp."""
        with self._lock:
            if uid in self._bots:
                self._bots[uid]['last_active'] = time.time()
                return self._bots[uid]['bot']
        return None

    def start_bot(self, uid, tier='free', allowed_pairs=None):
        """Initialize and start a new bot instance for a user."""
        with self._lock:
            if uid in self._bots:
                # Already running
                return self._bots[uid]['bot']
                
            try:
                from src.bot import BotEngine
                
                # In a full implementation, you'd pass user-specific API keys to BotEngine here
                # bot = BotEngine(user_api_key, user_api_secret)
                bot = BotEngine() 
                
                # Apply tier limits to the bot instance
                bot.tier = tier
                if allowed_pairs:
                    bot.allowed_pairs = allowed_pairs
                
                # Start the trading loop in a background thread for this specific user
                trading_thread = threading.Thread(
                    target=bot.run,
                    name=f"BotThread_{uid}",
                    daemon=True
                )
                trading_thread.start()
                
                self._bots[uid] = {
                    "bot": bot,
                    "thread": trading_thread,
                    "last_active": time.time()
                }
                
                print(f"[BotManager] Started new bot instance for user {uid} (Tier: {tier})")
                return bot
                
            except Exception as e:
                print(f"[BotManager] Failed to start bot for user {uid}: {e}")
                import traceback
                traceback.print_exc()
                return None

    def _stop_bot_internal(self, uid):
        """Internal helper to stop a bot without acquiring the lock."""
        if uid in self._bots:
            bot = self._bots[uid]['bot']
            # Signal the bot to stop its main loop
            if hasattr(bot, 'running'):
                bot.running = False
            # Wait a moment for the thread to exit gracefully if needed
            print(f"[BotManager] Stopped bot instance for user {uid}")

    def stop_bot(self, uid):
        """Explicitly stop and remove a user's bot instance."""
        with self._lock:
            if uid in self._bots:
                self._stop_bot_internal(uid)
                del self._bots[uid]
                return True
        return False
        
    def get_active_bot_count(self):
        with self._lock:
            return len(self._bots)
