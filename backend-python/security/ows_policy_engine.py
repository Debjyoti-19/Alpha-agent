import os
import json
import datetime
from typing import Dict, Any, Tuple, Optional

class OWSPolicyEngine:
    """
    The 'Security Guard' for the Alpha-Agent.
    Deterministic validation of all AI-suggested trades.
    """
    
    def __init__(self, audit_file: str = "security_audit.json"):
        self.audit_path = os.path.join(os.path.dirname(__file__), "..", audit_file)
        
        # OWS Hard Rules
        self.POLICY = {
            "max_leverage": 20,
            "whitelist_symbols": ["SOL", "BTC", "ETH"],
            "max_trade_notional_usd": 1000.0,
            "max_daily_volume_usd": 5000.0
        }

    def validate_strategy(self, strategy: Dict[str, Any], daily_volume: float) -> Tuple[bool, Optional[str]]:
        """
        Validates a StrategyObject against the OWS policy.
        Returns (is_valid, reason).
        """
        symbol = strategy.get("symbol", "").upper()
        leverage = int(strategy.get("leverage", 1))
        # Use either size_usd or suggested_size_usd
        size_usd = float(strategy.get("size_usd") or strategy.get("suggested_size_usd") or 0)
        notional_value = size_usd * leverage

        # Rule 1: Whitelist Check
        if symbol not in self.POLICY["whitelist_symbols"]:
            reason = f"Asset '{symbol}' is not in the approved whitelist."
            self._log_violation(strategy, reason)
            return False, reason

        # Rule 2: Max Leverage Check
        if leverage > self.POLICY["max_leverage"]:
            reason = f"Leverage {leverage}x exceeds the OWS hard cap of {self.POLICY['max_leverage']}x."
            self._log_violation(strategy, reason)
            return False, reason

        # Rule 3: Max Trade Size Check
        if notional_value > self.POLICY["max_trade_notional_usd"]:
            reason = f"Trade value ${notional_value:.2f} exceeds the single-trade limit of ${self.POLICY['max_trade_notional_usd']}."
            self._log_violation(strategy, reason)
            return False, reason

        # Rule 4: Daily Volume Check
        if (daily_volume + notional_value) > self.POLICY["max_daily_volume_usd"]:
            reason = f"This trade would push daily volume to ${daily_volume + notional_value:.2f}, exceeding the ${self.POLICY['max_daily_volume_usd']} limit."
            self._log_violation(strategy, reason)
            return False, reason

        return True, None

    def _log_violation(self, strategy: Dict[str, Any], reason: str):
        """
        Appends a violation record to the security audit log.
        """
        log_entry = {
            "timestamp": datetime.datetime.now().isoformat(),
            "reason": reason,
            "strategy": strategy
        }
        
        logs = []
        if os.path.exists(self.audit_path):
            try:
                with open(self.audit_path, 'r') as f:
                    logs = json.load(f)
            except:
                pass
        
        logs.append(log_entry)
        
        with open(self.audit_path, 'w') as f:
            json.dump(logs, f, indent=2)
        print(f"[OWS-POLICY] SECURITY VIOLATION LOGGED: {reason}")

if __name__ == "__main__":
    engine = OWSPolicyEngine()
    # Test rejection
    bad_trade = {"symbol": "DOGE", "leverage": 50, "size_usd": 100}
    valid, msg = engine.validate_strategy(bad_trade, 0)
    print(f"Valid: {valid} | Reason: {msg}")
