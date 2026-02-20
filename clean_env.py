import os

def clean_env():
    valid_lines = []
    if not os.path.exists('.env'):
        return

    with open('.env', 'r') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#'):
                valid_lines.append(line)
                continue
            
            if '=' in line:
                key, val = line.split('=', 1)
                key = key.strip()
                # Heuristic to fix merged comments like "TrueComma-separated..."
                # If value is boolean-like followed by text, truncate it
                if val.startswith('True') and len(val) > 4 and val[4].isalpha():
                     val = 'True'
                if val.startswith('False') and len(val) > 5 and val[5].isalpha():
                     val = 'False'
                
                # Further cleanup if it has commas but looks like a boolean key?
                # STRATEGY_MTF_FILTER=False historical -> False
                if key in ['STRATEGY_MTF_FILTER', 'STRATEGY_SMC', 'STRATEGY_PATTERNS']: 
                     # Check if it should be boolean
                     # STRATEGY_PATTERNS was True,DOGE... which is a list?
                     # Wait, STRATEGY_PATTERNS might be a boolean toggle in config.py but list in env?
                     # Let's just fix the obvious garbage: "False historical data..."
                     if val.startswith('False '):
                         val = 'False'
                
                valid_lines.append(f"{key}={val}")

    with open('.env', 'w') as f:
        f.write('\n'.join(valid_lines) + '\n')
    print("Cleaned .env file")

if __name__ == '__main__':
    clean_env()
