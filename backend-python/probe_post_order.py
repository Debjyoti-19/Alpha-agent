import asyncio
import json
from execution.pacifica_client import PacificaClient

async def p():
    c = PacificaClient()
    paths = [
        "/order",
        "/orders",
        "/orders/create",
        "/orders/market",
        "/trade",
        "/position"
    ]
    
    payload = {
        "symbol": "SOL",
        "side": "bid",
        "amount": "0.1",
        "order_type": "market",
        "instrument_type": "perpetual"
    }
    
    print("--- PROBING POST ENDPOINTS ---")
    for path in paths:
        try:
            r = await c._request("POST", path, json_body=payload)
            print(f"SUCCESS {path} -> {r}")
            return
        except Exception as e:
            # We ignore 401/400 as progress (path found), but 404 is a failure
            if "404" not in str(e):
                print(f"PATH FOUND: {path} -> {e}")
            else:
                print(f"404 Not Found: {path}")

if __name__ == "__main__":
    asyncio.run(p())
