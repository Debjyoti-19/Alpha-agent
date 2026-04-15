import asyncio
import json
import os
import datetime
import websockets
from typing import Dict, Any, List
from .pacifica_client import PacificaClient
from .rehydration_service import RehydrationService

class Watchtower:
    """
    The 24/7 Guardian of the Alpha-Agent.
    Monitors Mark Prices vs Liquidation Prices via WebSockets.
    """
    
    def __init__(self, alert_file: str = "alerts.json"):
        self.ws_url = "wss://test-ws.pacifica.fi/ws"
        self.client = PacificaClient()
        self.rehydrator = RehydrationService(self.client)
        self.alert_path = os.path.join(os.path.dirname(__file__), "..", alert_file)
        
        # Internal State
        self.monitored_positions = {} # symbol -> {side, size, liquidation_price, mark_price}
        self.is_running = False
        self.alert_threshold = 0.05 # 5% distance from liquidation

    async def start(self):
        """
        Main entry point for the Watchtower.
        Handles rehydration and starts the WS loop.
        """
        self.is_running = True
        
        # 1. Rehydrate on startup
        active_positions = await self.rehydrator.get_active_positions()
        for p in active_positions:
            self.monitored_positions[p["symbol"]] = p
            
        # 2. Start WebSocket and Heartbeat tasks
        await asyncio.gather(
            self._websocket_loop(),
            self._heartbeat_loop()
        )

    async def _websocket_loop(self):
        """
        Manages the persistent WebSocket connection.
        """
        while self.is_running:
            try:
                print(f"[Watchtower] Connecting to {self.ws_url}...")
                async with websockets.connect(self.ws_url) as ws:
                    # 1. Subscribe to Public Prices
                    await self._subscribe_prices(ws)
                    
                    # 2. Listen for messages
                    async for message in ws:
                        data = json.loads(message)
                        await self._handle_event(data)
                        
            except Exception as e:
                print(f"[Watchtower] WebSocket Connection lost: {e}. Reconnecting in 5s...")
                await asyncio.sleep(5)

    async def _subscribe_prices(self, ws):
        """
        Subscribes to market data for all symbols being monitored.
        """
        symbols = list(self.monitored_positions.keys())
        if not symbols:
            # Default to SOL if none active (so the WS stays alive)
            symbols = ["SOL"]
            
        msg = {
            "op": "subscribe",
            "topic": "prices",
            "symbols": symbols
        }
        await ws.send(json.dumps(msg))
        print(f"[Watchtower] Subscribed to price feeds for: {symbols}")

    async def _handle_event(self, data: Dict[str, Any]):
        """
        Processes price and position updates.
        """
        # Logic for Pacifica Event schema
        # Expected: {"topic": "prices", "data": {"symbol": "SOL", "mark": 85.66}}
        if data.get("topic") == "prices":
            symbol = data.get("data", {}).get("symbol")
            mark_price = float(data.get("data", {}).get("mark", 0))
            
            if symbol in self.monitored_positions:
                pos = self.monitored_positions[symbol]
                pos["mark_price"] = mark_price
                await self._check_margin_health(symbol)

    async def _check_margin_health(self, symbol: str):
        """
        Evaluates risk and fires alerts if distance to liquidation is < 5%.
        """
        pos = self.monitored_positions[symbol]
        mark = pos.get("mark_price", 0)
        liq = pos.get("liquidation_price", 0)
        
        if mark == 0 or liq == 0:
            return
            
        # Calculate distance %
        distance = abs(mark - liq) / mark
        
        if distance < self.alert_threshold:
            alert_msg = f"CRITICAL MARGIN ALERT: {symbol} is {distance:.2%} from liquidation! (Mark: {mark}, Liq: {liq})"
            print(f"[Watchtower] ⚠️ {alert_msg}")
            await self._record_alert(symbol, alert_msg, distance)

    async def _record_alert(self, symbol: str, message: str, distance: float):
        """
        Saves alert to persistence file.
        """
        alert = {
            "timestamp": datetime.datetime.now().isoformat(),
            "symbol": symbol,
            "message": message,
            "distance": distance
        }
        
        # Load existing alerts
        alerts = []
        if os.path.exists(self.alert_path):
            try:
                with open(self.alert_path, 'r') as f:
                    alerts = json.load(f)
            except:
                pass
        
        alerts.append(alert)
        with open(self.alert_path, 'w') as f:
            json.dump(alerts, f, indent=2)

    async def _heartbeat_loop(self):
        """
        Periodic health check log.
        """
        while self.is_running:
            active_count = len(self.monitored_positions)
            print(f"[Watchtower] Heartbeat: System Healthy | Monitoring {active_count} positions.")
            await asyncio.sleep(60)

if __name__ == "__main__":
    tower = Watchtower()
    try:
        asyncio.run(tower.start())
    except KeyboardInterrupt:
        print("[Watchtower] Manual shutdown triggered.")
