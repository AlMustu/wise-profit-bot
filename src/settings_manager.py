import os
import dotenv

class SettingsManager:
    """
    Manages reading and writing to the .env file safely for the Dashboard.
    """
    def __init__(self, env_path=".env"):
        self.env_path = env_path
        self._load()

    def _load(self):
        self.config = dotenv.dotenv_values(self.env_path)

    def get(self, key, default=None):
        return self.config.get(key, default)

    def set(self, key, value):
        """
        Updates the key in memory and writes to file.
        """
        # Convert to string
        val_str = str(value)
        self.config[key] = val_str
        
        # Read current lines to preserve comments
        lines = []
        if os.path.exists(self.env_path):
            with open(self.env_path, 'r') as f:
                lines = f.readlines()

        new_lines = []
        key_found = False
        
        for line in lines:
            stripped = line.strip()
            # Check if line starts with key=
            if stripped.startswith(f"{key}=") or stripped.startswith(f"{key} ="):
                new_lines.append(f"{key}={val_str}\n")
                key_found = True
            else:
                new_lines.append(line)
        
        if not key_found:
            # Append to end
            if new_lines and not new_lines[-1].endswith('\n'):
                new_lines.append('\n')
            new_lines.append(f"{key}={val_str}\n")
            
        with open(self.env_path, 'w') as f:
            f.writelines(new_lines)
            
        # Reload dotenv
        dotenv.load_dotenv(self.env_path, override=True)
        self._load()

    def get_all_pairs(self):
        """Returns list of pairs from config"""
        raw = self.get("TRADING_PAIRS", "")
        return [p.strip() for p in raw.split(",") if p.strip()]

    def save_pairs(self, pairs_list):
        """Saves list of pairs to config"""
        val = ",".join(pairs_list)
        self.set("TRADING_PAIRS", val)
