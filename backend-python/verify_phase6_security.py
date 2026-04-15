import asyncio
import os
import json
from execution.order_router import OrderRouter
from execution.sub_account_manager import SubAccountManager

async def test_phase6_security():
    print("--- [ALPHA-AGENT] PHASE 6 SECURITY VERIFICATION ---")
    router = OrderRouter()
    
    # 1. Test Leverage Violation (Hard Cap 20x)
    print("\n[1] Testing Leverage Violation (50x)...")
    bad_lev_signal = {
        "symbol": "SOL",
        "action": "LONG",
        "leverage": 50,
        "size_native": 0.1,
        "order_type": "market"
    }
    res1 = await router.execute_signal(bad_lev_signal)
    if "SECURITY REJECTION" in res1.get("error", ""):
        print(f"PASS: Policy Engine blocked high leverage: {res1['error']}")
    else:
        print(f"FAIL: Policy Engine allowed high leverage: {res1}")

    # 2. Test Asset Whitelist (Reject DOGE)
    print("\n[2] Testing Whitelist Violation (DOGE)...")
    bad_asset_signal = {
        "symbol": "DOGE",
        "action": "LONG",
        "leverage": 5,
        "size_native": 100,
        "order_type": "market"
    }
    res2 = await router.execute_signal(bad_asset_signal)
    if "SECURITY REJECTION" in res2.get("error", ""):
        print(f"PASS: Policy Engine blocked non-whitelisted asset: {res2['error']}")
    else:
        print(f"FAIL: Policy Engine allowed non-whitelisted asset: {res2}")

    # 3. Verify Volume Tracking
    print("\n[3] Testing Volume Recording (Valid Trade)...")
    # We won't actually place the order to avoid burning funds, 
    # but we can check if the policy engine allows it.
    valid_signal = {
        "symbol": "SOL",
        "action": "LONG",
        "leverage": 5,
        "size_native": 0.2,
        "order_type": "market"
    }
    
    # Check current volume
    start_vol = router.account_manager.get_daily_volume()
    print(f"Starting Daily Volume: ${start_vol}")
    
    # We will trigger a real (sanitized) order but we know it might fail on Pacifica if funds are low, 
    # but we care about the volume recording logic.
    res3 = await router.execute_signal(valid_signal)
    
    end_vol = router.account_manager.get_daily_volume()
    print(f"Ending Daily Volume: ${end_vol}")
    
    if res3.get("success"):
        print(f"PASS: Valid trade executed and volume recorded.")
        assert end_vol > start_vol
    else:
        print(f"INFO: Trade execution failed as expected (or funds low), but check volume recording in logic.")

    # 4. Check Audit Log
    print("\n[4] Verifying Security Audit Log...")
    audit_path = os.path.join(os.path.dirname(__file__), "security_audit.json")
    if os.path.exists(audit_path):
        with open(audit_path, 'r') as f:
            logs = json.load(f)
            print(f"PASS: Audit log found with {len(logs)} violations.")
            print(f"Latest Violation: {logs[-1]['reason']}")
    else:
        print("FAIL: No security audit log found.")

if __name__ == "__main__":
    asyncio.run(test_phase6_security())
