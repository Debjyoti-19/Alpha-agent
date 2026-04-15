from solders.keypair import Keypair
import base58

class AgentKeyManager:
    """
    Handles generation, loading, and management of the Agent Keypair.
    The Agent Key is an Ed25519 keypair registered with Pacifica.
    """
    
    @staticmethod
    def generate_keypair() -> str:
        """Generates a fresh keypair and returns the base58 private key."""
        kp = Keypair()
        # bytes(kp) returns the 64-byte secret key (extended private key)
        return base58.b58encode(bytes(kp)).decode('utf-8')

    @staticmethod
    def get_keypair_from_base58(b58_string: str) -> Keypair:
        """Reconstructs a solders Keypair from a base58 string."""
        secret_bytes = base58.b58decode(b58_string)
        return Keypair.from_bytes(secret_bytes)

    @staticmethod
    def get_public_key(b58_string: str) -> str:
        """Returns the public key string for a given base58 private key."""
        kp = AgentKeyManager.get_keypair_from_base58(b58_string)
        return str(kp.pubkey())

if __name__ == "__main__":
    # Quick self-test
    b58_pk = AgentKeyManager.generate_keypair()
    pubkey = AgentKeyManager.get_public_key(b58_pk)
    print(f"Generated Agent Key (B58): {b58_pk[:10]}...")
    print(f"Public Key: {pubkey}")
