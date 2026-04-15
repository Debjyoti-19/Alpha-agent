import math
from typing import Dict, Any, Optional
from .pacifica_client import PacificaClient
from .sub_account_manager import SubAccountManager
from security.ows_policy_engine import OWSPolicyEngine

class OrderRouter:
    """
    Sanitizes and routes trading signals to the chosen execution venue.
    Handles market rules (tick size, lot size), risk checks, and OWS security policy.
    """
    
    def __init__(self):
        self.client = PacificaClient()
        self.account_manager = SubAccountManager()
        self.policy_engine = OWSPolicyEngine()

    async def sanitize_order(self, signal: Dict[str, Any]) -> Dict[str, Any]:
        """
        Applies exchange-specific rounding rules to price and amount.
        Uses live instrument metadata from the exchange.
        """
        symbol = signal.get("symbol", "SOL").upper()
        info = await self.client.get_market_info(symbol)
        
        if not info:
            print(f"[OrderRouter] Warning: No market info for {symbol}, using defaults.")
            tick_size = 0.01
            lot_size = 0.01
        else:
            tick_size = float(info.get("tick_size", "0.01"))
            lot_size = float(info.get("lot_size", "0.01"))
        
        # 1. Round amount down to lot size
        amount = float(signal.get("size_native", 0))
        if amount > 0:
            steps = math.floor(amount / lot_size)
            signal["size_native"] = round(steps * lot_size, 8)
            
        # 2. Round prices (Entry, TP, SL) to tick size
        for key in ["price", "take_profit_price", "stop_loss_price"]:
            if signal.get(key):
                p = float(signal[key])
                steps = round(p / tick_size)
                signal[key] = round(steps * tick_size, 8)
                
        return signal

    async def execute_signal(self, signal: Dict[str, Any]) -> Dict[str, Any]:
        """
        Processes a StrategyObject and routes to Pacifica.
        Validated against OWS Policy before execution.
        """
        # 1. OWS Security Check (Hard Guardrails)
        daily_vol = self.account_manager.get_daily_volume()
        is_safe, reason = self.policy_engine.validate_strategy(signal, daily_vol)
        
        if not is_safe:
            return {
                "success": False,
                "error": f"SECURITY REJECTION: {reason}"
            }

        # 2. Sanitize (Rounding)
        signal = await self.sanitize_order(signal)
        
        # 3. Risk Check (Budget / Allocation)
        price_data = await self.client.get_market_price(signal["symbol"])
        price_list = price_data.get("data", [])
        
        if isinstance(price_list, list) and len(price_list) > 0:
            current_price = float(price_list[0].get("price", 0))
        else:
            print(f"[OrderRouter] Warning: Could not fetch price for {signal['symbol']}, using 0.")
            current_price = 0.0

        notional_value = signal["size_native"] * current_price
        
        if not self.account_manager.check_risk_limit(notional_value):
            return {
                "success": False,
                "error": f"Risk Rejection: Notional value ${notional_value:.2f} exceeds allocation ${self.account_manager.get_allocation():.2f}"
            }

        # 4. Route to Client
        print(f"[OrderRouter] Executing {signal['action']} {signal['size_native']} {signal['symbol']} @ approx {current_price}")
        try:
            response = await self.client.post_order(
                symbol=signal["symbol"],
                side=signal["action"], 
                amount=str(signal["size_native"]),
                order_type=signal.get("order_type", "market"),
                take_profit_price=signal.get("take_profit_price"),
                stop_loss_price=signal.get("stop_loss_price")
            )
            
            # 5. Post-Execution: Record Volume
            if response.get("success"):
                self.account_manager.record_trade_volume(notional_value)
                
            return response
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def close_position(self, symbol: str) -> Dict[str, Any]:
        """
        Safely closes an existing position using reduce-only.
        """
        positions = await self.client.get_positions()
        pos = next((p for p in positions.get("data", []) if p["symbol"] == symbol.upper()), None)
        
        if not pos:
            return {"success": False, "error": f"No active position for {symbol}"}
            
        size = abs(float(pos["size"]))
        side = "SHORT" if float(pos["size"]) > 0 else "LONG" 
        
        temp_signal = {"symbol": symbol, "size_native": size}
        temp_signal = await self.sanitize_order(temp_signal)
        
        return await self.client.post_order(
            symbol=symbol,
            side=side,
            amount=str(temp_signal["size_native"]),
            order_type="market",
            reduce_only=True
        )
