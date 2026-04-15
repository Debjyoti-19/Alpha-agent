import os
import time
import httpx
import json
from typing import Dict, Any, Optional
from dotenv import load_dotenv
from security.agent_key_manager import AgentKeyManager
from security.request_signer import RequestSigner

load_dotenv()

class PacificaClient:
    """
    Async client for Pacifica Finance REST API (Testnet).
    Handles automatic authentication using Agent Key signatures.
    """

    def __init__(self):
        self.api_url = os.getenv("PACIFICA_API_URL", "https://test-api.pacifica.fi/api/v1")
        self.master_wallet = os.getenv("MASTER_WALLET_ADDRESS")
        self.agent_private_key = os.getenv("AGENT_PRIVATE_KEY_B58")
        self._market_info_cache = {}
        
        if not self.master_wallet or not self.agent_private_key:
            raise ValueError("MASTER_WALLET_ADDRESS and AGENT_PRIVATE_KEY_B58 must be set in .env")

        # Initialize Agent Keypair
        self.agent_kp = AgentKeyManager.get_keypair_from_base58(self.agent_private_key)
        self.agent_pubkey = str(self.agent_kp.pubkey())

    async def _request(self, method: str, path: str, params: Optional[Dict] = None, json_body: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Internal helper for making signed requests.
        """
        # Ensure path starts with / and doesn't duplicate /api/v1 if included in api_url
        url = f"{self.api_url.rstrip('/')}/{path.lstrip('/')}"
        
        # Ensure params and operation_data are not None
        params = params if params is not None else {}
        operation_data = json_body if json_body else {}
        
        # Shared metadata for both signature and body
        ts = int(time.time() * 1000)
        expiry = 5000
        
        # Determine message type for signing based on endpoint
        if method.upper() == "POST":
            if "/orders/create_market" in path:
                msg_type = "create_market_order"
            elif "/orders/create" in path:
                msg_type = "create_order"
            else:
                msg_type = "generic"
        else:
            msg_type = "read" 
            
        # Generate Signature (ONLY on the operation data)
        signature = RequestSigner.sign_payload(
            operation_data, 
            self.agent_kp, 
            msg_type=msg_type,
            timestamp=ts
        )
        
        # Construct the final request payload (Flat)
        # Authentication fields + Operation fields (SDK excludes 'type' from body)
        final_payload = {
            "account": self.master_wallet,
            "agent_wallet": self.agent_pubkey,
            "signature": signature,
            "timestamp": ts,
            "expiry_window": expiry,
            **operation_data 
        }
        
        # For GET, authentication goes in query parameters
        if method.upper() == "GET":
            params.update({
                "account": self.master_wallet,
                "agent_wallet": self.agent_pubkey,
                "signature": signature,
                "timestamp": ts,
                "expiry_window": expiry
            })

        # Final Headers
        headers = {
            "Content-Type": "application/json"
        }
        
        # Rate Limit Key
        pf_api_key = os.getenv("PF_API_KEY")
        if pf_api_key: headers["PF-API-KEY"] = pf_api_key

        async with httpx.AsyncClient() as client:
            if method.upper() == "GET":
                response = await client.get(url, params=params, headers=headers)
            elif method.upper() == "POST":
                response = await client.post(url, json=final_payload, headers=headers)
            else:
                raise ValueError(f"Unsupported method: {method}")

            if response.status_code != 200:
                print(f"Error {response.status_code}: {response.text}")
                response.raise_for_status()

            return response.json()

    async def get_balance(self) -> Dict[str, Any]:
        """
        Fetches the USDC balance for the master wallet on Pacifica.
        Endpoint: GET /account?account=...
        """
        return await self._request("GET", "/account")

    async def get_market_info(self, symbol: str = "SOL") -> Dict[str, Any]:
        """
        Fetches market metadata like tick_size and lot_size.
        Caches results to minimize API calls.
        """
        if symbol.upper() in self._market_info_cache:
            return self._market_info_cache[symbol.upper()]

        data = await self._request("GET", "/info")
        # In Pacifica, /info returns a list of instruments directly in 'data'
        instruments = data.get("data", [])
        for inst in instruments:
            if inst.get("symbol") == symbol.upper():
                self._market_info_cache[symbol.upper()] = inst
                return inst
        
        return {}

    async def get_market_price(self, symbol: str = "SOL") -> Dict[str, Any]:
        """
        Fetches current market trade data (includes price).
        Endpoint: GET /trades?symbol=SOL
        """
        return await self._request("GET", "/trades", params={"symbol": symbol})

    async def get_positions(self) -> Dict[str, Any]:
        """
        Fetches active perpetual positions.
        """
        # Based on diagnostics, account info might contain positions or a dedicated endpoint is used.
        # We will try the direct /positions endpoint which is standard.
        return await self._request("GET", "/positions")

    async def get_open_orders(self, symbol: Optional[str] = None) -> Dict[str, Any]:
        """
        Fetches current open orders.
        """
        params = {}
        if symbol:
            params["symbol"] = symbol
        return await self._request("GET", "/orders/open", params=params)

    async def post_order(self, 
                   symbol: str, 
                   side: str, 
                   amount: str, 
                   order_type: str = "market",
                   price: Optional[str] = None,
                   reduce_only: bool = False,
                   take_profit_price: Optional[str] = None,
                   stop_loss_price: Optional[str] = None) -> Dict[str, Any]:
        """
        Places a new order on Pacifica.
        Supports optional Take-Profit and Stop-Loss triggers.
        """
        import uuid
        
        # Symbol alignment: Testnet uses "SOL", "BTC", "ETH"
        payload = {
            "symbol": symbol.upper(),
            "side": "bid" if side.lower() in ["buy", "long", "bid"] else "ask",
            "amount": str(amount),
            "slippage_percent": "1.0",
            "client_order_id": str(uuid.uuid4()),
            "reduce_only": reduce_only
        }
        
        # Add Trigger Orders (TP/SL) if provided
        if take_profit_price:
            payload["take_profit"] = {"stop_price": str(take_profit_price)}
        if stop_loss_price:
            payload["stop_loss"] = {"stop_price": str(stop_loss_price)}
        
        # Only add price/type for non-market (limit) orders
        if order_type.lower() != "market":
            payload["order_type"] = order_type.lower()
            payload["price"] = price if price else "0"
            payload["instrument_type"] = 1
            endpoint = "/orders/create"
        else:
            endpoint = "/orders/create_market"

        return await self._request("POST", endpoint, json_body=payload)

if __name__ == "__main__":
    import asyncio
    
    async def test():
        client = PacificaClient()
        try:
            print("Checking connectivity (Market Price)...")
            price = await client.get_market_price()
            print(f"SOL-PERP Price: {price}")
            
            print("\nChecking authentication (Account Balance)...")
            balance = await client.get_balance()
            print(f"Balance: {balance}")
        except Exception as e:
            print(f"Test Failed: {e}")

    asyncio.run(test())
