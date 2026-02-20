"""
Reset Database Script
Clears all trades from the database to start fresh.
"""
import sys
import os
import sqlite3

# Add src to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.database_manager import DatabaseManager

def reset_trades():
    print("⚠️  WARNING: This will DELETE ALL TRADE HISTORY!")
    print("Are you sure? (y/n)")
    choice = input().lower()
    
    if choice != 'y':
        print("Aborted.")
        return

    try:
        db = DatabaseManager()
        with db._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM trades")
            conn.commit()
            
        print("✅ Trade history cleared successfully!")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    reset_trades()
