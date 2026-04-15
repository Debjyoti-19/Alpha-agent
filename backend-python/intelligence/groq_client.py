import os
import json
from typing import Dict, Any, List
from groq import AsyncGroq
from dotenv import load_dotenv

class GroqClient:
    """
    Asynchronous client for Groq Llama-3 inference.
    Enforces JSON mode for structured strategy generation.
    """
    
    def __init__(self):
        load_dotenv()
        self.api_key = os.getenv("GROQ_API_KEY")
        if not self.api_key:
            raise ValueError("GROQ_API_KEY not found in environment")
            
        self.client = AsyncGroq(api_key=self.api_key)
        # Using the fast demo-friendly model
        self.model = "llama-3.3-70b-versatile"

    async def get_structured_output(self, system_prompt: str, user_message: str) -> Dict[str, Any]:
        """
        Sends prompts to Groq and returns a parsed JSON object.
        """
        try:
            chat_completion = await self.client.chat.completions.create(
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ],
                model=self.model,
                response_format={"type": "json_object"},
                temperature=0.1,  # Low temperature for deterministic extraction
            )
            
            content = chat_completion.choices[0].message.content
            return json.loads(content)
            
        except Exception as e:
            print(f"[GroqClient] Error during inference: {str(e)}")
            return {"error": str(e)}

if __name__ == "__main__":
    import asyncio
    
    async def test():
        client = GroqClient()
        res = await client.get_structured_output("You are a JSON assistant. Output a hello message.", "Hi")
        print(res)
        
    asyncio.run(test())
