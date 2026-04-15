import asyncio
import os
import sys
from dotenv import load_dotenv

# Add current dir to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from execution.pacifica_client import PacificaClient
from execution.order_router import OrderRouter

async def test_execution():
    print("--- [ALPHA-AGENT] TRADE EXECUTION VERIFICATION ---")
    load_dotenv()
    
    router = OrderRouter()
    
    # 1. Prepare Signal
    # We will go LONG 0.2 SOL as a test
    test_signal = {
        "symbol": "SOL",
        "action": "LONG",
        "size_native": 0.2,
        "order_type": "market"
    }
    
    try:
        print(f"[1] Placing Market Order: {test_signal['action']} {test_signal['size_native']} {test_signal['symbol']}...")
        response = await router.execute_signal(test_signal)
        
        if response.get("success"):
            order_data = response.get("data", {})
            order_id = order_data.get("order_id")
            print(f"SUCCESS: Order placed!")
            print(f"    - Order ID: {order_id}")
            print(f"    - Full Response: {response}")
            
            print("\n[2] Verifying Position Status...")
            # Wait for order to cycle (though it's market)
            await asyncio.sleep(2)
            positions = await router.client.get_positions()
            
            # Look for SOL position
            sol_pos = next((p for p in positions.get("data", []) if p["symbol"] == "SOL"), None)
            if sol_pos:
                print(f"POSITION DETECTED:")
                print(f"    - Symbol: {sol_pos['symbol']}")
                print(f"    - Size:   {sol_pos['size']}")
                print(f"    - Entry:  {sol_pos['entry_price']}")
            else:
                print("Note: Position not yet visible in summary. Check Pacifica dashboard.")
                
        else:
            print(f"FAILURE: Order rejected by exchange.")
            print(f"    - Error: {response.get('error')}")
            print(f"    - Details: {response}")

    except Exception as e:
        print(f"\nCRITICAL ERROR during execution: {str(e)}")

if __name__ == "__main__":
    asyncio.run(test_execution())
