import asyncio
import os
import json
from execution.pacifica_client import PacificaClient

async def main():
    client = PacificaClient()
    print("--- [ALPHA-AGENT] PACIFICA DIAGNOSTICS ---")
    
    # 1. Check Balance
    try:
        print("\n[1] Checking Account Balance...")
        balance = await client.get_balance()
        print(json.dumps(balance, indent=2))
    except Exception as e:
        print(f"Failed to get balance: {e}")

    # 2. Check Markets
    try:
        print("\n[2] Checking Active Markets...")
        # The endpoint for markets is usually GET /markets
        markets = await client._request("GET", "/markets")
        print(json.dumps(markets, indent=2))
    except Exception as e:
        print(f"Failed to get markets: {e}")

    # 3. Check Account Positions
    try:
        print("\n[3] Checking Account Positions...")
        positions = await client.get_positions()
        print(json.dumps(positions, indent=2))
    except Exception as e:
        print(f"Failed to get positions: {e}")

if __name__ == "__main__":
    asyncio.run(main())
