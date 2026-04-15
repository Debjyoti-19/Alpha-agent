import sys
import os

# Add current directory to path so we can import our modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from security.agent_key_manager import AgentKeyManager
from security.request_signer import RequestSigner

def run_security_test():
    print("--- [ALPHA-AGENT] SECURITY TEST ---")
    
    # 1. Generate Key
    print("[1] Generating new Agent Keypair...")
    pk_b58 = AgentKeyManager.generate_keypair()
    kp = AgentKeyManager.get_keypair_from_base58(pk_b58)
    pubkey = str(kp.pubkey())
    print(f"    - Public Key: {pubkey}")
    
    # 2. Prepare Payload
    print("[2] Preparing dummy trade payload...")
    payload = {
        "account": "UserWalletPubKey12345",
        "market": "SOL-PERP",
        "side": "bid",
        "size": 120,
        "leverage": 5
    }
    
    # 3. Sign
    print("[3] Signing payload...")
    signature = RequestSigner.sign_payload(payload, kp)
    print(f"    - Signature (B58): {signature}")
    print(f"    - Injected Timestamp: {payload['timestamp']}")
    
    # 4. Verify
    print("[4] Verifying signature...")
    is_valid = RequestSigner.verify_payload(payload, signature, pubkey)
    
    if is_valid:
        print("SUCCESS: Signature is valid and payload integrity preserved.")
    else:
        print("FAILURE: Signature verification failed.")
        sys.exit(1)

if __name__ == "__main__":
    run_security_test()
