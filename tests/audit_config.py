
import sys
import os

# Add project root to path (parent directory)
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.config import STRATEGY_LIQUIDATION, WEIGHT_INSTITUTIONAL
from src.strategies.strategy_engine import StrategyEngine

print(f"STRATEGY_LIQUIDATION: {STRATEGY_LIQUIDATION}")
print(f"WEIGHT_INSTITUTIONAL: {WEIGHT_INSTITUTIONAL}")

se = StrategyEngine()
print("StrategyEngine initialized.")

# Check if weights loaded
if hasattr(se, 'liquidation_analyzer'):
    print("Liquidation Analyzer: PRESENT")
else:
    print("Liquidation Analyzer: MISSING")

print("Audit Complete.")
