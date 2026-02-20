"""
Strategy Profiles - Pre-configured trading strategies with optimized parameters.
Each profile tunes weights, timeframes, and risk levels for specific trading styles.
"""
import os
from typing import Dict, Any, Optional

# ============================================================================
# STRATEGY PROFILES
# ============================================================================

STRATEGY_PROFILES = {
    "Ultra Scalp (1m)": {
        "TIMEFRAME": "1m",
        "TREND_TIMEFRAME": "15m",
        "WEIGHT_LIQUIDITY_SWEEP": 3.5,
        "WEIGHT_HIDDEN_DIV": 2.0,
        "WEIGHT_VOL_POC": 1.0,
        "WEIGHT_EMA": 1.5,
        "STOP_LOSS_PCT": 0.005,  # 0.5%
        "TAKE_PROFIT_PCT": 0.01,  # 1%
        "RISK_PER_TRADE": 5.0,
        "STRATEGY_GLOBAL_24H": True,
        "STRATEGY_MTF_FILTER": True,
        "WEIGHT_ASTRO": 0.1,
        "MIN_CONFLUENCE": 1,
        "SCAN_INTERVAL": 15,
        "description": "Ultra-fast 1-minute scalping for quick wins. Tight stops, rapid execution.",
        "best_for": ["High volatility", "News events", "Quick profits"],
        "risk_level": "HIGH"
    },
    "Scalp (Aggressive)": {
        "TIMEFRAME": "5m",
        "TREND_TIMEFRAME": "1h",
        "WEIGHT_LIQUIDITY_SWEEP": 3.0,
        "WEIGHT_HIDDEN_DIV": 2.5,
        "WEIGHT_VOL_POC": 1.5,
        "WEIGHT_EMA": 1.5,
        "STOP_LOSS_PCT": 0.01,  # 1%
        "TAKE_PROFIT_PCT": 0.02,  # 2%
        "RISK_PER_TRADE": 10.0,
        "STRATEGY_GLOBAL_24H": True,
        "STRATEGY_MTF_FILTER": True,
        "WEIGHT_ASTRO": 0.3,
        "MIN_CONFLUENCE": 1,
        "SCAN_INTERVAL": 30,
        "description": "High-frequency hunting for liquidity sweeps and RSI divergences on 5m charts.",
        "best_for": ["Active markets", "Range breakouts", "Quick reversals"],
        "risk_level": "HIGH"
    },
    "Day Trade (Balanced)": {
        "TIMEFRAME": "1h",
        "TREND_TIMEFRAME": "4h",
        "WEIGHT_SMC_OB": 2.0,
        "WEIGHT_PATTERN_CHART": 2.0,
        "WEIGHT_HARMONIC": 1.5,
        "WEIGHT_EMA": 2.0,
        "STOP_LOSS_PCT": 0.03,  # 3%
        "TAKE_PROFIT_PCT": 0.06,  # 6%
        "RISK_PER_TRADE": 25.0,
        "STRATEGY_GLOBAL_24H": True,
        "STRATEGY_MTF_FILTER": True,
        "WEIGHT_ASTRO": 0.5,
        "MIN_CONFLUENCE": 2,
        "SCAN_INTERVAL": 60,
        "description": "Balanced intraday trading with moderate risk and steady returns.",
        "best_for": ["Trending markets", "Clear setups", "9-5 trading"],
        "risk_level": "MEDIUM"
    },
    "Swing (Consistent)": {
        "TIMEFRAME": "4h",
        "TREND_TIMEFRAME": "1d",
        "WEIGHT_SMC_OB": 2.5,
        "WEIGHT_PATTERN_CHART": 2.5,
        "WEIGHT_HARMONIC": 2.0,
        "WEIGHT_EMA": 2.5,
        "WEIGHT_SNR": 2.0,
        "STOP_LOSS_PCT": 0.06,  # 6%
        "TAKE_PROFIT_PCT": 0.15,  # 15%
        "RISK_PER_TRADE": 50.0,
        "STRATEGY_GLOBAL_24H": False,
        "STRATEGY_MTF_FILTER": True,
        "WEIGHT_ASTRO": 0.7,
        "MIN_CONFLUENCE": 2,
        "SCAN_INTERVAL": 300,
        "description": "Capture medium-term trends using Order Blocks and patterns on 4h charts.",
        "best_for": ["Strong trends", "Weekly positions", "Part-time traders"],
        "risk_level": "MEDIUM"
    },
    "Long-term (Trend Follower)": {
        "TIMEFRAME": "1d",
        "TREND_TIMEFRAME": "1w",
        "WEIGHT_EMA": 3.0,
        "WEIGHT_SENTIMENT": 2.5,
        "WEIGHT_SNR": 2.0,
        "WEIGHT_PATTERN_CHART": 2.0,
        "STOP_LOSS_PCT": 0.15,  # 15%
        "TAKE_PROFIT_PCT": 0.50,  # 50%
        "RISK_PER_TRADE": 100.0,
        "STRATEGY_GLOBAL_24H": True,
        "STRATEGY_MTF_FILTER": True,
        "WEIGHT_ASTRO": 1.0,
        "MIN_CONFLUENCE": 2,
        "SCAN_INTERVAL": 600,
        "description": "Macro trend following using EMAs and sentiment on daily charts.",
        "best_for": ["Bull markets", "Accumulation", "HODLing with strategy"],
        "risk_level": "LOW"
    },
    "Institution (Balanced)": {
        "TIMEFRAME": "1h",
        "TREND_TIMEFRAME": "4h",
        "WEIGHT_SMC_FVG": 2.5,
        "WEIGHT_VOL_POC": 2.5,
        "WEIGHT_LINREG": 2.0,
        "WEIGHT_EMA": 2.0,
        "WEIGHT_INSTITUTIONAL": 3.0,
        "STOP_LOSS_PCT": 0.03,
        "TAKE_PROFIT_PCT": 0.09,
        "RISK_PER_TRADE": 50.0,
        "STRATEGY_GLOBAL_24H": True,
        "STRATEGY_MTF_FILTER": True,
        "WEIGHT_ASTRO": 1.0,
        "MIN_CONFLUENCE": 3,
        "SCAN_INTERVAL": 120,
        "description": "Institutional approach using Volume Profile and FVGs for high-confluence entries.",
        "best_for": ["Large accounts", "Low frequency", "High win rate"],
        "risk_level": "LOW"
    },
    "AI Quant (Data-Driven)": {
        "TIMEFRAME": "1h",
        "TREND_TIMEFRAME": "4h",
        "WEIGHT_SMC_OB": 1.5,
        "WEIGHT_PATTERN_CHART": 1.5,
        "WEIGHT_EMA": 1.5,
        "WEIGHT_ML": 3.0,  # Heavy ML weight
        "WEIGHT_HURST": 2.0,
        "WEIGHT_ENTROPY": 2.0,
        "STOP_LOSS_PCT": 0.04,
        "TAKE_PROFIT_PCT": 0.10,
        "RISK_PER_TRADE": 30.0,
        "STRATEGY_GLOBAL_24H": True,
        "STRATEGY_MTF_FILTER": True,
        "WEIGHT_ASTRO": 0.5,
        "MIN_CONFLUENCE": 2,
        "SCAN_INTERVAL": 60,
        "description": "AI and quant-heavy strategy using ML predictions and mathematical indicators.",
        "best_for": ["Data-driven trading", "Algorithmic approach", "Pattern recognition"],
        "risk_level": "MEDIUM"
    },
    "Custom (Full Control)": {
        "TIMEFRAME": None,  # User defined
        "TREND_TIMEFRAME": None,
        "description": "User-defined parameters. All algorithmic toggles and weights are manually configured.",
        "best_for": ["Advanced users", "Strategy testing", "Custom rules"],
        "risk_level": "VARIABLE"
    }
}

# ============================================================================
# PROFILE MANAGER
# ============================================================================

class StrategyProfileManager:
    """
    Manages strategy profiles and applies them to the bot configuration.
    """
    def __init__(self):
        self.profiles = STRATEGY_PROFILES
        self.active_profile = "Day Trade (Balanced)"
    
    def get_profile(self, name: str) -> Optional[Dict[str, Any]]:
        """Get a specific profile by name."""
        return self.profiles.get(name)
    
    def list_profiles(self) -> list:
        """List all available profile names."""
        return list(self.profiles.keys())
    
    def get_profile_details(self) -> list:
        """Get summary of all profiles for UI display."""
        return [
            {
                "name": name,
                "description": profile.get("description", ""),
                "timeframe": profile.get("TIMEFRAME", "Custom"),
                "risk_level": profile.get("risk_level", "UNKNOWN"),
                "best_for": profile.get("best_for", [])
            }
            for name, profile in self.profiles.items()
        ]
    
    def apply_profile(self, name: str, config_module) -> tuple:
        """
        Apply a profile to the config module.
        Returns (success, message).
        """
        profile = self.get_profile(name)
        if not profile:
            return False, f"Profile '{name}' not found"
        
        if name == "Custom (Full Control)":
            return True, "Custom mode - configure manually"
        
        # Apply all settings from profile to config
        for key, value in profile.items():
            if key in ['description', 'best_for', 'risk_level']:
                continue  # Skip metadata
            if hasattr(config_module, key) and value is not None:
                setattr(config_module, key, value)
        
        self.active_profile = name
        return True, f"Applied profile: {name}"
    
    def get_recommended_profile(self, market_regime: str) -> str:
        """
        Recommend a profile based on current market regime.
        """
        recommendations = {
            "VOLATILE": "Scalp (Aggressive)",
            "TRENDING": "Swing (Consistent)",
            "BULLISH": "Long-term (Trend Follower)",
            "BEARISH": "Day Trade (Balanced)",  # Careful in bear
            "RANGING": "Day Trade (Balanced)"
        }
        return recommendations.get(market_regime, "Day Trade (Balanced)")

# Singleton instance
profile_manager = StrategyProfileManager()

def get_profile(name: str) -> Optional[Dict[str, Any]]:
    """Get a specific profile."""
    return profile_manager.get_profile(name)

def list_profiles() -> list:
    """List all profile names."""
    return profile_manager.list_profiles()

def apply_profile(name: str, config_module) -> tuple:
    """Apply a profile to config."""
    return profile_manager.apply_profile(name, config_module)
