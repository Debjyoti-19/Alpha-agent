import asyncio
import os
from execution.watchtower import Watchtower
from execution.pacifica_client import PacificaClient

async def test_watchtower():
    print("--- [ALPHA-AGENT] PHASE 7 WATCHTOWER VERIFICATION ---")
    
    # 1. Check if we have active positions to rehydrate
    client = PacificaClient()
    pos_data = await client.get_positions()
    active_count = len([p for p in pos_data.get("data", []) if abs(float(p.get("size", 0))) > 0])
    
    print(f"[Prep] Found {active_count} active positions on exchange.")

    # 2. Start the Watchtower in a background task
    tower = Watchtower()
    
    # We will run it for 70 seconds to ensure at least one Heartbeat (set to 60s)
    print("[Test] Starting Watchtower for 70 seconds...")
    try:
        # Run the start() in a timeout to verify it connects and stays alive
        # Note: Since start() uses gather(), we use wait_for
        try:
            await asyncio.wait_for(tower.start(), timeout=70)
        except asyncio.TimeoutError:
            print("\n[Test] Watchtower timed out after 70s as expected.")
            
        print("\n--- PHASE 7 RESULTS ---")
        print(f"Final Monitored Positions: {list(tower.monitored_positions.keys())}")
        
        if active_count > 0 and len(tower.monitored_positions) >= active_count:
            print("PASS: Rehydration successful.")
        elif active_count == 0:
            print("INFO: No positions found to rehydrate, but system started correctly.")
        else:
            print("FAIL: Rehydration missed positions.")

    except Exception as e:
        print(f"CRITICAL FAIL: {e}")

if __name__ == "__main__":
    asyncio.run(test_watchtower())
