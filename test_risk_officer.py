import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.risk_officer import RiskOfficerAgent
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Ignoring imports, use mock objects for isolated testing instead.
class MockDB:
    def get_all_trades(self):
        return []

class MockExchange:
    class MockInnerExchange:
        def fetch_ticker(self, symbol):
            return {'bid': 100, 'ask': 101}
    def __init__(self):
        self.exchange = self.MockInnerExchange()

def test_risk_officer():
    print("Initializing Database and Exchange...")
    db = MockDB()
    ex = MockExchange()
    
    print("\n--- Initializing Risk Officer Agent ---")
    cro = RiskOfficerAgent(db, ex)
    
    print("\n[Test 1] Confidence Check (Fail)")
    # Expected: Denied due to confidence < 70
    res1 = cro.evaluate_trade_proposal("TestAgent", "BTC/USDT", "LONG", 65.0)
    print(res1)
    
    print("\n[Test 2] Confidence Check (Pass)")
    # Expected: Approved 
    res2 = cro.evaluate_trade_proposal("TestAgent", "ETH/USDT", "SHORT", 85.0)
    print(res2)
    
    print("\n[Test 3] Global Market Risk Check (Halt Trigger)")
    # Trigger a massive BTC drop simulation
    halt_res = cro.assess_global_market_risk(dxy_change=0.5, btc_drop_1h=-12.5)
    print(f"Global Status: {halt_res}")
    
    print("\n[Test 4] Trade Proposal During HALT")
    # Expected: Denied due to system HALT
    res3 = cro.evaluate_trade_proposal("TestAgent", "SOL/USDT", "LONG", 99.0)
    print(res3)

if __name__ == '__main__':
    test_risk_officer()
