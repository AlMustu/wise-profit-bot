import time
from src.websocket_manager import WebSocketManager

print("Initializing CCXT Pro WebSocket Manager...")
ws = WebSocketManager('binance')
ws.start()

print("Subscribing to BTC/USDT...")
ws.subscribe_symbol('BTC/USDT')

print("Listening for 10 seconds...")
for i in range(10):
    price = ws.get_price('BTC/USDT')
    book = ws.get_orderbook('BTC/USDT')
    
    if price:
        print(f"[{i}s] BTC/USDT Price: ${price:.2f}")
    if book and 'bids' in book and book['bids']:
        print(f"[{i}s] Best Bid: ${book['bids'][0][0]:.2f} | Best Ask: ${book['asks'][0][0]:.2f}")
        
    time.sleep(1)
    
ws.stop()
print("Test Complete.")
