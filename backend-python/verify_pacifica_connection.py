import asyncio
import sys
import os

# Ensure we can import from the current directory
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from execution.pacifica_client import PacificaClient

async def run_verification():
    print("--- [ALPHA-AGENT] PACIFICA CONNECTIVITY VERIFICATION ---")
    
    try:
        client = PacificaClient()
        print(f"[1] Client Initialized.")
        print(f"    - Master Wallet: {client.master_wallet}")
        print(f"    - Agent PubKey:  {client.agent_pubkey}")
        
        print("\n[2] Testing Public API (Recent Trades)...")
        price_data = await client.get_market_price("SOL")
        print(f"    - SOL Price Data: {str(price_data)[:100]}...")
        
        print("\n[3] Testing Private API (Account Info & Balance)...")
        print("    - Sending signed request to /account...")
        balance_data = await client.get_balance()
        print(f"    - Account Data: {balance_data}")

        print("\n[4] Testing Account Balance...")
        balance_data = await client.get_balance()
        print(f"    - Balance Data: {balance_data}")
        
        print("\nSUCCESS: Pacifica SDK is live and authenticated.")
        
    except Exception as e:
        print(f"\nFAILURE: {str(e)}")
        print("\nPotential issues:")
        print("1. Are your .env variables correct?")
        print("2. Is the Pacifica Testnet API currently reachable?")
        print("3. Has this Agent Key been registered on the Pacifica Dashboard?")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(run_verification())
