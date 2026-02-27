import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.alpha_analyst import AlphaAnalystAgent

class MockDB:
    pass

class MockExchange:
    pass

def test_alpha_analyst():
    print("Initializing Alpha Analyst...")
    alpha = AlphaAnalystAgent(MockDB(), MockExchange())
    
    print("\n--- Current Weights ---")
    print(alpha.current_weights)
    
    print("\n--- Simulating Background Research Evolution ---")
    alpha.perform_background_research()
    
    print("\n--- Evolved Weights ---")
    print(alpha.current_weights)
    
    print("\n--- Internal Debate Logs (Boardroom UI Data) ---")
    for log in alpha.debate_logs:
        print(f"[{log['agent']}] {log['thought']}")

if __name__ == '__main__':
    test_alpha_analyst()
