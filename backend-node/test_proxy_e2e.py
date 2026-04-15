import requests
import json
import time

NODE_URL = "http://localhost:3001/api"

def test_e2e_proxy():
    print("--- [ALPHA-AGENT] PHASE 8 PROXY E2E VERIFICATION ---")

    # 1. Auth Login
    print("\n[1] Testing Authentication (Login)...")
    login_res = requests.post(f"{NODE_URL}/auth/login", json={"walletAddress": "7CDeBm...EEDow"})
    if login_res.status_code == 200:
        token = login_res.json().get("token")
        print(f"PASS: Issued JWT: {token[:20]}...")
    else:
        print(f"FAIL: Login failed: {login_res.text}")
        return

    headers = {"Authorization": f"Bearer {token}"}

    # 2. Test Account Status Proxy
    print("\n[2] Testing Status Proxy (Account Health)...")
    status_res = requests.get(f"{NODE_URL}/agent/status", headers=headers)
    if status_res.status_code == 200:
        print(f"PASS: Received status: {json.dumps(status_res.json().get('balance', {}), indent=2)}")
    else:
        print(f"FAIL: Status proxy failed: {status_res.status_code} {status_res.text}")

    # 3. Test Chat Proxy (Intelligence Layer)
    print("\n[3] Testing Chat Proxy (Long SOL Request)...")
    chat_res = requests.post(f"{NODE_URL}/agent/chat", headers=headers, json={
        "message": "I want to long SOL at 5x leverage",
        "symbol": "SOL"
    })
    
    if chat_res.status_code == 200:
        data = chat_res.json()
        print(f"PASS: Proxy returned StrategyObject: {data.get('intent')}")
        print(f"Agent Reasoning: {data.get('reasoning')}")
        if data.get("suggested_size_usd"):
            print(f"Risk Suggestion: ${data.get('suggested_size_usd')}")
    else:
        print(f"FAIL: Chat proxy failed: {chat_res.status_code} {chat_res.text}")

    # 4. Final Security Check (Try without token)
    print("\n[4] Testing Unauthorized Access Rejection...")
    unauth_res = requests.get(f"{NODE_URL}/agent/status")
    if unauth_res.status_code == 401:
        print("PASS: Access denied without token.")
    else:
        print(f"FAIL: Unauthorized access was allowed: {unauth_res.status_code}")

if __name__ == "__main__":
    test_e2e_proxy()
