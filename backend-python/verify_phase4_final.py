import asyncio
import json
from execution.order_router import OrderRouter
from execution.sub_account_manager import SubAccountManager

async def test_phase4_final():
    print("--- [ALPHA-AGENT] PHASE 4 FINAL VERIFICATION ---")
    router = OrderRouter()
    account = SubAccountManager()

    # 1. Test Risk Rejection (Budget Limit)
    print("\n[1] Testing Risk Rejection (Oversized Trade)...")
    huge_signal = {
        "symbol": "SOL",
        "action": "LONG",
        "size_native": 1000.0, # Way too much (~$86k)
        "order_type": "market"
    }
    rejection = await router.execute_signal(huge_signal)
    if "Risk Rejection" in rejection.get("error", ""):
        print(f"SUCCESS: Risk manager blocked trade: {rejection['error']}")
    else:
        print(f"FAILURE: Risk manager allowed trade? {rejection}")

    # 2. Test Rounding & Multi-Order (Market + TP/SL)
    print("\n[2] Placing Market Order + TP/SL (Sanitized)...")
    # Using a messy size like 0.25678 to test rounding
    valid_signal = {
        "symbol": "SOL",
        "action": "LONG",
        "size_native": 0.25678, 
        "order_type": "market",
        "take_profit_price": 500.0,
        "stop_loss_price": 10.0
    }
    
    # We should see the sanitization logs
    response = await router.execute_signal(valid_signal)
    
    if response.get("success"):
        print(f"SUCCESS: Order placed with triggers!")
        print(f"    - Order ID: {response['data'].get('order_id')}")
        print(f"    - Sanitized Size: {valid_signal['size_native']}")
        print(f"    - Full Response: {response}")
    else:
        print(f"FAILURE: {response}")

if __name__ == "__main__":
    asyncio.run(test_phase4_final())
