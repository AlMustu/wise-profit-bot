from src.bot import BotEngine
import time
import os

def main():
    """
    Main entry point for the autonomous bot.
    """
    print("==========================================")
    print("   ULTIMATE CRYPTO BOT - AUTONOMOUS MODE  ")
    print("   Century Build (100 Modules)            ")
    print("==========================================")
    
    try:
        # Initialize Bot
        bot = BotEngine()
        
        # Start Main Loop
        print("[MAIN] Starting Strategy Loop...")
        while True:
            try:
                # Trading logic here
                bot.run()
            except KeyboardInterrupt:
                print("\n[MAIN] Stopping bot...")
                break
            except Exception as e:
                print(f"[MAIN] Error in loop: {e}")
                time.sleep(10)
                
    except Exception as e:
        print(f"[MAIN] Fatal Error: {e}")
        raise

if __name__ == "__main__":
    main()
