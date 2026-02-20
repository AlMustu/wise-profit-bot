"""
TEST SCRIPT: Institutional Features Proof of Concept
Run this to see the "Institutional Grade" upgrades in action.
It demonstrates:
1. Real-time WebSocket Price Stream (Speed)
2. Live Order Book Analysis (Vision)
3. Cross-Exchange Arbitrage Scan (Profit)
"""
import time
import sys
import os

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '.'))

from src.websocket_manager import WebSocketManager
from src.order_book import OrderBookAnalyzer
from src.exchange_manager import ExchangeManager
from src.config import ORDER_BOOK_DEPTH

def test_websocket():
    print("\n" + "="*50)
    print("1. TESTING WEBSOCKET SPEED (Binance)")
    print("="*50)
    
    # Initialize without keys for public stream test if needed, 
    # but we use the class defaults which pull from config
    ws = WebSocketManager(exchange_id='binance')
    
    print("[TEST] Connecting to Binance WebSocket Stream...")
    ws.start()
    
    print("[TEST] Waiting for data stream to stabilize (5s)...")
    time.sleep(5)
    
    symbols = ['BTC/USDT', 'ETH/USDT', 'SOL/USDT', 'BNB/USDT']
    print(f"\n[TEST] Sampling Real-Time Prices for {symbols}:")
    
    for _ in range(5):
        print(f"\n--- T: {time.strftime('%H:%M:%S')} ---")
        for sym in symbols:
            price = ws.get_price(sym)
            if price:
                print(f"   📊 {sym:<8}: ${price:,.2f} (Live)")
            else:
                print(f"   ⏳ {sym:<8}: Waiting for update...")
        time.sleep(1)
        
    return ws

def test_order_book(exchange):
    print("\n" + "="*50)
    print("2. TESTING ORDER BOOK VISION (Depth Analysis)")
    print("="*50)
    
    ob = OrderBookAnalyzer(exchange)
    symbol = 'BTC/USDT'
    
    print(f"[TEST] Fetching L2 Order Book for {symbol} ({ORDER_BOOK_DEPTH} levels)...")
    analysis = ob.analyze(symbol)
    
    if not analysis.get('can_trade', False):
        print(f"[TEST] Failed to fetch book: {analysis.get('reason')}")
        return

    print(f"\n[VISION DECODED] {symbol}")
    print(f"   ➤ Best Bid:    ${analysis['best_bid']:,.2f}")
    print(f"   ➤ Best Ask:    ${analysis['best_ask']:,.2f}")
    print(f"   ➤ Spread:      {analysis['spread_pct']:.4%}")
    print(f"   ➤ Imbalance:   {analysis['imbalance_ratio']:.2f} (Ratio > 1.0 is Bullish)")
    print(f"   ➤ Wall Check:  {analysis['wall_type']} (Is there a massive wall?)")
    print(f"   ➤ Vis Depth:   ${analysis['liquidity_score']*10000:,.0f} (Approx Value)")
    
    print("\n[TEST] Checking Trade Safety (Simulation):")
    # Simulate a Buy
    check_buy = ob.check_trade_safety(symbol, 'buy', 1000)
    print(f"   ✅ Buy Safety:  {'SAFE' if check_buy['safe'] else 'RISKY'} ({check_buy['reason']})")
    
    # Simulate a Sell
    check_sell = ob.check_trade_safety(symbol, 'sell', 1000)
    print(f"   ✅ Sell Safety: {'SAFE' if check_sell['safe'] else 'RISKY'} ({check_sell['reason']})")

def test_arbitrage(exchange_binance, ws_manager):
    print("\n" + "="*50)
    print("3. TESTING ARBITRAGE SCANNER (Profit Check)")
    print("="*50)
    
    # Init KuCoin (Secondary)
    print("[TEST] Initializing KuCoin (Secondary Leg)...")
    try:
        from src.config import EXCHANGES
        exchange_kucoin = ExchangeManager('kucoin')
    except Exception as e:
        print(f"[TEST] Could not init KuCoin: {e}")
        print("Skipping Arbitrage Test.")
        return

    symbol = 'BTC/USDT'
    print(f"\n[TEST] Comparing {symbol} prices...")
    
    # Get Prices
    p1 = ws_manager.get_price(symbol)
    p2 = exchange_kucoin.get_market_price(symbol)
    
    if p1 and p2:
        diff = p1 - p2
        spread_pct = abs(diff) / min(p1, p2)
        
        print(f"   🏦 Binance (WSS): ${p1:,.2f}")
        print(f"   🏦 KuCoin (REST): ${p2:,.2f}")
        print(f"   ⚡ Spread:        ${diff:+.2f} ({spread_pct:.4%})")
        
        if spread_pct > 0.005:
            print("   🚀 OPPORTUNITY: YES (Spread > 0.5%)")
        else:
            print("   💤 OPPORTUNITY: NO (Spread too low)")
    else:
        print("   ❌ Creating comparison failed (missing data)")

if __name__ == "__main__":
    try:
        # Init Exchange
        exchange = ExchangeManager('binance')
        
        # 1. Test WSS
        ws = test_websocket()
        
        # Link WSS to Exchange
        exchange.set_ws_manager(ws)
        
        # 2. Test Order Book
        test_order_book(exchange)
        
        # 3. Test Arb
        test_arbitrage(exchange, ws)
        
        print("\n" + "="*50)
        print("TEST COMPLETE. Stopping WSS...")
        ws.stop()
        print("Exiting.")
        
    except KeyboardInterrupt:
        print("Interrupted.")
    except Exception as e:
        print(f"CRITICAL ERROR: {e}")
        import traceback
        traceback.print_exc()
