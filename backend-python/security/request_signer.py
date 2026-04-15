import json
import time
from solders.keypair import Keypair
from typing import Dict, Any, Optional

class RequestSigner:
    """
    Signs Pacifica API requests using the Agent Key.
    """

    @staticmethod
    def recursive_sort_keys(obj: Any) -> Any:
        """
        Recursively sorts dictionary keys to ensure canonical JSON representation.
        Required by Pacifica Finance for nested object signing.
        """
        if isinstance(obj, dict):
            return {k: RequestSigner.recursive_sort_keys(obj[k]) for k in sorted(obj.keys())}
        if isinstance(obj, list):
            return [RequestSigner.recursive_sort_keys(i) for i in obj]
        return obj

    @staticmethod
    def sign_payload(payload: Dict[str, Any], 
                     keypair: Keypair, 
                     msg_type: str = "create_market_order",
                     timestamp: Optional[int] = None) -> str:
        """
        Signs a payload using Pacifica's official SDK pattern.
        envelope = { "data": payload, **header }
        header = { "timestamp", "expiry_window", "type" }
        """
        ts = timestamp if timestamp else int(time.time() * 1000)
        
        # 1. Construct the envelope
        # The SDK requires the operational data to be inside a 'data' key
        # while metadata fields are at the top level of the signed object.
        signing_message = {
            "data": payload,
            "timestamp": ts,
            "expiry_window": 5000,
            "type": msg_type
        }
        
        # 2. Canonicalize using RECURSIVE sorting
        sorted_message = RequestSigner.recursive_sort_keys(signing_message)
        message_string = json.dumps(
            sorted_message, 
            separators=(',', ':')
        )
        
        # 3. Sign and return Base58 string
        signature = keypair.sign_message(message_string.encode('utf-8'))
        return str(signature)

    @staticmethod
    def verify_payload(payload: Dict[str, Any], signature_b58: str, pubkey_str: str) -> bool:
        """
        Utility to verify a signature locally (for testing).
        """
        from solders.pubkey import Pubkey
        from solders.signature import Signature
        
        message_string = json.dumps(
            payload, 
            separators=(',', ':'), 
            sort_keys=True
        )
        message_bytes = message_string.encode('utf-8')
        
        pubkey = Pubkey.from_string(pubkey_str)
        signature = Signature.from_string(signature_b58)
        
        return signature.verify(pubkey, message_bytes)

if __name__ == "__main__":
    # Quick self-test
    from agent_key_manager import AgentKeyManager
    
    kp_b58 = AgentKeyManager.generate_keypair()
    kp = AgentKeyManager.get_keypair_from_base58(kp_b58)
    
    test_payload = {"action": "trade", "asset": "SOL-PERP", "size": 1.5}
    sig = RequestSigner.sign_payload(test_payload, kp)
    
    is_valid = RequestSigner.verify_payload(test_payload, sig, str(kp.pubkey()))
    print(f"Payload: {test_payload}")
    print(f"Signature: {sig[:20]}...")
    print(f"Verification: {'Passed' if is_valid else 'Failed'}")
