import time
import random
import sys
import os
from src.mev_arbitrage import FlashLoanArbEngine

# ANSI Colors for terminal hacker vibe
CYAN = '\033[96m'
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
RESET = '\033[0m'
BOLD = '\033[1m'

def print_slow(text, delay=0.03):
    for char in text:
        sys.stdout.write(char)
        sys.stdout.flush()
        time.sleep(delay)
    print()

def main():
    os.system('cls' if os.name == 'nt' else 'clear')
    
    print(f"{CYAN}{BOLD}======================================================{RESET}")
    print(f"{CYAN}{BOLD}      WISEPROFIT GOD MODE: MEV FLASH LOAN ARBITRAGE   {RESET}")
    print(f"{CYAN}{BOLD}======================================================{RESET}\n")
    
    print_slow(f"{YELLOW}Initializing zero-capital risk protocols...{RESET}", 0.05)
    time.sleep(0.5)
    print_slow(f"{YELLOW}Connecting to private Ethereum RPC node...{RESET}")
    time.sleep(0.5)
    print_slow(f"{GREEN}Connected! Mempool stream synchronized.{RESET}\n")
    
    engine = FlashLoanArbEngine()
    # Suppress normal logging for the matrix effect
    engine.logger.setLevel(100)
    
    print(f"{BOLD}Listening to pending transactions for WETH/USDC across AMMs...{RESET}\n")
    time.sleep(1)
    
    base_price = 3000.00
    
    for i in range(1, 40):
        # Simulate normal market noise
        noise_uni = random.uniform(-2, 2)
        noise_sushi = random.uniform(-2, 2)
        
        price_uni = base_price + noise_uni
        price_sushi = base_price + noise_sushi
        
        # Squeeze the prices to avoid accidental arb before we want it
        if abs(price_uni - price_sushi) > 3.0:
            price_sushi = price_uni + random.uniform(-1, 1)
            
        sys.stdout.write(f"\r{CYAN}[Block {19345000 + i}] Scanning... | Uniswap: ${price_uni:.2f} | Sushiswap: ${price_sushi:.2f} | Spread: {abs(price_uni - price_sushi):.2f}{RESET}")
        sys.stdout.flush()
        time.sleep(0.15)
        
        # Trigger the massive whale dump to create spread
        if i == 25:
            print(f"\n\n{RED}{BOLD}🚨 WHALE DUMP DETECTED ON SUSHISWAP (5,000 WETH SOLD) 🚨{RESET}")
            time.sleep(1)
            price_sushi = base_price - 45.00 # Instant 1.5% drop on Sushi
            price_uni = base_price - 2.00 # Uni hasn't reacted fully yet
            
            sys.stdout.write(f"\r{CYAN}[Block {19345000 + i}] Scanning... | Uniswap: ${price_uni:.2f} | Sushiswap: ${price_sushi:.2f} | Spread: {abs(price_uni - price_sushi):.2f}{RESET}\n")
            
            payload = engine.scan_mempool_arb("WETH", "USDC", price_uni, price_sushi)
            if payload:
                print(f"\n{GREEN}{BOLD}⚡ SPREAD EXCEEDS AAVE FLASH LOAN FEE (0.09%) + GAS. INITIATING ARBITRAGE! ⚡{RESET}\n")
                time.sleep(1.5)
                
                print_slow(f"{YELLOW}[>] 1. Connecting to Web3 RPC...{RESET}")
                time.sleep(1)
                
                print_slow(f"{YELLOW}[>] 2. Compiling Transaction Payload for FlashBot.sol ({engine.FLASHBOT_CONTRACT_ADDRESS})...{RESET}")
                time.sleep(1.2)
                
                print_slow(f"{YELLOW}[>] 3. Estimating Gas and Slippage parameters...{RESET}")
                time.sleep(1.2)
                
                print_slow(f"{YELLOW}[>] 4. Signing Transaction with Private Key...{RESET}")
                time.sleep(1.5)
                
                print_slow(f"{YELLOW}[>] 5. Broadcasting to Ethereum Mempool...{RESET}")
                time.sleep(2)
                
                print(f"\n{CYAN}--- WEB3 EXECUTION LOG ---{RESET}")
                # Execute the REAL Web3 transaction attempt
                result = engine.execute_flash_loan(payload)
                print(f"{CYAN}--------------------------{RESET}\n")
                
                if result['status'] == 'success':
                    print(f"{GREEN}{BOLD}✅ BLOCK MINED! ATOMIC TRANSACTION SUCCESSFUL.{RESET}")
                    print(f"{CYAN}======================================================{RESET}")
                    print(f"{GREEN}{BOLD}� NET PROFIT: +${payload['net_profit_est']:,.2f} (Risked $0 Capital){RESET}")
                    print(f"� TX HASH: {result['tx_hash']}")
                    print(f"{CYAN}======================================================{RESET}\n")
                else:
                    print(f"{RED}{BOLD}❌ WEB3 EXECUTION FAILED.{RESET}")
                    print(f"{RED}Reason: {result.get('reason', 'Unknown error')}{RESET}")
                    print(f"{YELLOW}Note: To execute this LIVE, you must deploy src/contracts/FlashBot.sol to Ethereum and configure ETH_RPC_URL and BOT_PRIVATE_KEY in your .env file.{RESET}\n")
                break
                
    time.sleep(1)
    print(f"{CYAN}Returning to monitoring mode...{RESET}\n")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nShutdown.")
