import sys
import os

# Add root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.exchange_manager import ExchangeManager

try:
    em = ExchangeManager()
    print(f"Exchange initialized: {em.exchange_id}")
    
    symbols = ['BTC/USDT', '1000SATS/USDT', 'ANKR/USDT']
    for sym in symbols:
        price = em.get_market_price(sym)
        print(f"{sym}: {price}")
        
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
