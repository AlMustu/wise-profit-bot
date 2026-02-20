import sqlite3

try:
    conn = sqlite3.connect('trading_bot.db')
    cursor = conn.cursor()
    
    # Check table structure
    cursor.execute("PRAGMA table_info(trades)")
    columns = [info[1] for info in cursor.fetchall()]
    print(f"Columns: {columns}")
    
    # query open trades
    cursor.execute("SELECT id, symbol, entry_price, amount, status, pnl FROM trades WHERE status='OPEN'")
    rows = cursor.fetchall()
    
    print(f"\nFound {len(rows)} Open Trades:")
    for row in rows:
        id, symbol, entry, amount, status, pnl = row
        print(f"ID: {id} | Symbol: {symbol} | Entry: {entry} | Amount: {amount} | PnL: {pnl}")
        
    conn.close()
except Exception as e:
    print(f"Error: {e}")
