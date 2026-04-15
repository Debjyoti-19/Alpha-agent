import uvicorn
import json
import os
from fastapi import FastAPI, HTTPException, Body
from fastapi.middleware.cors import CORSMiddleware
from typing import Dict, Any

from intelligence.intent_parser import IntentParser
from execution.order_router import OrderRouter
from execution.pacifica_client import PacificaClient

app = FastAPI(title="Alpha-Agent Intelligence Layer")

# Allow CORS for the Node.js proxy and local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Core Services
intent_parser = IntentParser()
order_router = OrderRouter()
pacifica = PacificaClient()

@app.get("/health")
async def health():
    return {"status": "OK", "service": "fastapi-agent"}

@app.get("/account/status")
async def get_status():
    """
    Returns the real-time balance and positions from Pacifica.
    """
    try:
        balance = await pacifica.get_balance()
        positions = await pacifica.get_positions()
        volume_info = order_router.account_manager.get_state()
        return {
            "success": True,
            "balance": balance.get("data", {}),
            "positions": positions.get("data", []),
            "volume": {
                "current": volume_info.get("daily_volume_usdc", 0),
                "limit": 5000.0 
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/security/audit")
async def get_audit_logs():
    """
    Returns the history of OWS policy rejections.
    """
    file_path = "security_audit.json"
    if not os.path.exists(file_path):
        return {"success": True, "logs": []}
        
    try:
        with open(file_path, "r") as f:
            logs = json.load(f)
            # Return last 20 logs for the demo
            return {"success": True, "logs": logs[-20:]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/intelligence/chat")
async def chat(payload: Dict[str, Any] = Body(...)):
    """
    Parses natural language into a structured StrategyObject.
    """
    message = payload.get("message")
    symbol = payload.get("symbol", "SOL")
    
    if not message:
        raise HTTPException(status_code=400, detail="Missing message")
        
    try:
        strategy = await intent_parser.parse_message(message, symbol)
        return strategy.dict()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/execution/execute")
async def execute(strategy: Dict[str, Any] = Body(...)):
    """
    Validates against OWS and executes a confirmed strategy.
    """
    try:
        # Note: In a real app, 'size_native' is calculated by the frontend
        # based on the AI's 'suggested_size_usd' and current price.
        # We ensure it has a default if not provided for testing.
        if "size_native" not in strategy and "suggested_size_usd" in strategy:
           # Simple approximation for demo if native size is missing
           strategy["size_native"] = 0.1 

        result = await order_router.execute_signal(strategy)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
