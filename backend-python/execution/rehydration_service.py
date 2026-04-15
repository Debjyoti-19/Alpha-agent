import asyncio
from typing import List, Dict, Any
from .pacifica_client import PacificaClient

class RehydrationService:
    """
    Service responsible for syncing the Watchtower with the real exchange state.
    Used on startup to resume monitoring active positions.
    """
    
    def __init__(self, client: PacificaClient):
        self.client = client

    async def get_active_positions(self) -> List[Dict[str, Any]]:
        """
        Fetches positions from Pacifica and filters for active ones.
        """
        print("[Rehydration] Scanning Pacifica for active positions...")
        try:
            positions_data = await self.client.get_positions()
            # The structure we found: {"success": True, "data": [...]}
            all_positions = positions_data.get("data", [])
            
            # Formatted positions for the Watchtower
            active = []
            for p in all_positions:
                size = float(p.get("size", 0))
                if abs(size) > 0:
                    active.append({
                        "symbol": p.get("symbol"),
                        "side": "LONG" if size > 0 else "SHORT",
                        "size": abs(size),
                        "entry_price": float(p.get("entry_price", 0)),
                        "liquidation_price": float(p.get("liquidation_price", 0))
                    })
            
            print(f"[Rehydration] Found {len(active)} active positions to monitor.")
            return active
            
        except Exception as e:
            print(f"[Rehydration] Critical Error during sync: {e}")
            return []

if __name__ == "__main__":
    # Diagnostic helper
    async def run_sync():
        client = PacificaClient()
        service = RehydrationService(client)
        positions = await service.get_active_positions()
        for p in positions:
            print(f" -> Monitoring {p['symbol']} {p['side']} (Size: {p['size']})")
            
    asyncio.run(run_sync())
