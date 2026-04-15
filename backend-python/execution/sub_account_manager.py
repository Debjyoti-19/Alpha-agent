import os
import json
import datetime
from typing import Dict, Any, Optional

class SubAccountManager:
    """
    Manages the Agent's allocated budget and sub-account state.
    Ensures the agent doesn't over-trade the master wallet's balance.
    Tracks daily volume limits for security.
    """
    
    def __init__(self, state_file: str = "account_state.json"):
        # Put state in the backend root
        self.state_path = os.path.join(os.path.dirname(__file__), "..", state_file)
        self.state = self._load_state()

    def _load_state(self) -> Dict[str, Any]:
        if os.path.exists(self.state_path):
            with open(self.state_path, 'r') as f:
                state = json.load(f)
                return self._check_daily_reset(state)
        return self._check_daily_reset({
            "allocated_usdc": 1000.0,
            "daily_volume_usdc": 0.0,
            "last_reset_date": ""
        })

    def _check_daily_reset(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Resets daily volume if the date has changed.
        """
        today = datetime.date.today().isoformat()
        if state.get("last_reset_date") != today:
            state["daily_volume_usdc"] = 0.0
            state["last_reset_date"] = today
            self._save_state_manual(state)
        return state

    def _save_state_manual(self, state):
        with open(self.state_path, 'w') as f:
            json.dump(state, f, indent=2)

    def _save_state(self):
        with open(self.state_path, 'w') as f:
            json.dump(self.state, f, indent=2)

    def get_allocation(self) -> float:
        return self.state.get("allocated_usdc", 0.0)

    def get_daily_volume(self) -> float:
        self._check_daily_reset(self.state)
        return self.state.get("daily_volume_usdc", 0.0)

    def record_trade_volume(self, amount_usd: float):
        self._check_daily_reset(self.state)
        self.state["daily_volume_usdc"] += amount_usd
        self._save_state()
        print(f"[SubAccount] Recorded volume ${amount_usd:.2f} | Total today: ${self.state['daily_volume_usdc']:.2f}")

    def set_allocation(self, amount: float):
        self.state["allocated_usdc"] = amount
        self._save_state()

    def check_risk_limit(self, order_value_usdc: float) -> bool:
        """
        Check if the order exceeds the allocated budget.
        """
        return order_value_usdc <= self.get_allocation()

if __name__ == "__main__":
    manager = SubAccountManager()
    print(f"Agent Allocation: ${manager.get_allocation()}")
    print(f"Daily Volume: ${manager.get_daily_volume()}")
