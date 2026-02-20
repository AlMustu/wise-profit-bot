"""
Runtime Settings Manager
Handles dynamic settings that can be changed from the frontend without restarting the bot.
Uses a JSON file for cross-process communication between API server and bot.
"""
import os
import json
import time

RUNTIME_SETTINGS_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'runtime_settings.json')

# Default values
DEFAULTS = {
    'signal_threshold': 4.0,
    'strategy_mtf_filter': True,
    'paper_balance': 1000.0,  # Simulated balance for paper trading
    'risk_per_trade': 50.0,   # Trade amount in USD
    'active_mode': 'Day Trading',
    'timeframe': '1h',
    'quote_currency': 'USDT',  # Default quote currency for trading pairs
    'last_updated': 0
}


def load_settings():
    """Load runtime settings from JSON file."""
    if os.path.exists(RUNTIME_SETTINGS_FILE):
        try:
            # Force file system sync (Windows cache bypass)
            os.stat(RUNTIME_SETTINGS_FILE)
            with open(RUNTIME_SETTINGS_FILE, 'r') as f:
                content = f.read()
                settings = json.loads(content)
                # Merge with defaults for any missing keys
                for key, default in DEFAULTS.items():
                    if key not in settings:
                        settings[key] = default
                return settings
        except (json.JSONDecodeError, IOError) as e:
            print(f"[RUNTIME] Error loading settings: {e}")
            pass
    return DEFAULTS.copy()

def save_settings(settings):
    """Save runtime settings to JSON file."""
    settings['last_updated'] = time.time()
    try:
        with open(RUNTIME_SETTINGS_FILE, 'w') as f:
            json.dump(settings, f, indent=2)
        return True
    except IOError as e:
        print(f"[RUNTIME] Error saving settings: {e}")
        return False

def get_setting(key, default=None):
    """Get a single setting value."""
    settings = load_settings()
    return settings.get(key, default if default is not None else DEFAULTS.get(key))

def set_setting(key, value):
    """Set a single setting value."""
    settings = load_settings()
    settings[key] = value
    return save_settings(settings)

def update_settings(updates: dict):
    """Update multiple settings at once."""
    settings = load_settings()
    settings.update(updates)
    return save_settings(settings)

# Initialize settings file if it doesn't exist
if not os.path.exists(RUNTIME_SETTINGS_FILE):
    save_settings(DEFAULTS)
    print(f"[RUNTIME] Created {RUNTIME_SETTINGS_FILE}")
