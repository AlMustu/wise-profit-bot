import sys
import os
import time
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.execution_agent import ExecutionAgent

class MockDB:
    pass

class MockExchange:
    def __init__(self, name):
        self.exchange_id = name

def test_execution_agent():
    print("Initializing Execution Agent (SOR)...")
    exe = ExecutionAgent(MockDB(), MockExchange('binance'), multi_exchange_sync=True)
    
    print("\n--- Test 1: Small Market Order (<$1k) ---")
    res1 = exe.route_trade("BTC/USDT", "LONG", 500.0, 65000.0)
    print(res1)
    
    print("\n--- Test 2: Institutional Iceberg Order (+$1k) ---")
    res2 = exe.route_trade("ETH/USDT", "LONG", 50000.0, 3500.0)
    print(res2)
    
    print("\n[Waiting for Iceberg Thread to execute (simulated ~15s)]...")
    time.sleep(15) 
    
    print("\n--- Internal Debate Logs (Boardroom UI Data) ---")
    for log in exe.debate_logs:
        print(f"[{log['agent']}] {log['thought']}")

if __name__ == '__main__':
    test_execution_agent()
