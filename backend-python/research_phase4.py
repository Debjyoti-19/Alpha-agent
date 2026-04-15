import asyncio
import json
from execution.pacifica_client import PacificaClient

async def research():
    client = PacificaClient()
    print("--- PACIFICA RESEARCH ---")
    
    # 1. Fetch Order History Sample
    try:
        print("[1] Fetching Order History...")
        history = await client._request("GET", "/orders/history")
        if history.get("data") and len(history["data"]) > 0:
            print("SAMPLE ORDER:")
            print(json.dumps(history["data"][0], indent=2))
        else:
            print("No order history found for this account.")
    except Exception as e:
        print(f"History Fetch Failed: {e}")

    # 2. Probe for Markets Metadata
    print("\n[2] Probing for Markets Metadata...")
    potential_endpoints = [
        "/markets",
        "/market/list",
        "/tickers",
        "/exchange/info",
        "/rules"
    ]
    for ep in potential_endpoints:
        try:
            resp = await client._request("GET", ep)
            print(f"SUCCESS {ep}: {str(resp)[:200]}...")
        except:
            print(f"FAILED {ep}")

if __name__ == "__main__":
    asyncio.run(research())
