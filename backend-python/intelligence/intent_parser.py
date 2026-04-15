import os
from typing import Dict, Any, Optional
from .groq_client import GroqClient
from .strategy_schema import StrategyObject
from execution.pacifica_client import PacificaClient

class IntentParser:
    """
    The Intelligence Orchestrator.
    Combines live market data + user intent + AI reasoning to generate strategies.
    """
    
    def __init__(self):
        self.groq = GroqClient()
        self.pacifica = PacificaClient()
        
        # Load the base system prompt
        prompt_path = os.path.join(os.path.dirname(__file__), "system_prompt.txt")
        with open(prompt_path, 'r') as f:
            self.system_prompt_template = f.read()

    async def parse_message(self, user_message: str, symbol: str = "SOL") -> StrategyObject:
        """
        Fetches live context and parses the user message via Groq.
        """
        # 1. Fetch Live Context for Risk Management
        try:
            # We fetch account info to get the actual USDC balance (Equity)
            balance_data = await self.pacifica.get_balance()
            equity = float(balance_data.get("data", {}).get("usdc_balance", 1000.0))
            
            # Fetch current market price for calculations
            price_data = await self.pacifica.get_market_price(symbol)
            price_list = price_data.get("data", [])
            current_price = float(price_list[0].get("price", 0)) if price_list else 0.0
            
        except Exception as e:
            print(f"[IntentParser] Warning: Could not fetch live context: {e}")
            equity = 1000.0
            current_price = 0.0

        # 2. Inject Context into System Prompt (Safe replacement for JSON braces)
        final_system_prompt = self.system_prompt_template.replace("{equity}", str(equity))
        final_system_prompt = final_system_prompt.replace("{price}", str(current_price))
        final_system_prompt = final_system_prompt.replace("{symbol}", str(symbol))
        # 3. Call Groq
        raw_json = await self.groq.get_structured_output(final_system_prompt, user_message)
        
        # 4. Validate and returning StrategyObject
        if "error" in raw_json:
            return StrategyObject(intent="CHAT", reasoning=f"Error: {raw_json['error']}")
            
        return StrategyObject(**raw_json)

if __name__ == "__main__":
    import asyncio
    
    async def test():
        parser = IntentParser()
        print("\n--- Testing Incomplete Message ---")
        res1 = await parser.parse_message("I want to long SOL")
        print(f"Agent Response: {res1.clarification_question}")
        
        print("\n--- Testing Complete Message (2% Risk Check) ---")
        res2 = await parser.parse_message("Long SOL 5x")
        print(f"Agent Suggestion: {res2.reasoning}")
        print(f"Suggested Size: ${res2.suggested_size_usd}")
        
    asyncio.run(test())
