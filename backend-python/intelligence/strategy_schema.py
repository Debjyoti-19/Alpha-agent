from typing import Optional, Dict, Any, List
from enum import Enum
from pydantic import BaseModel, Field

class IntentType(str, Enum):
    TRADE = "TRADE"         # Execution-ready trade
    CLARIFY = "CLARIFY"     # Needs more info (leverage, symbol, etc.)
    CHAT = "CHAT"           # General inquiry or support
    CLOSE = "CLOSE"         # Closing a position

class StrategyObject(BaseModel):
    """
    The structured output from the Intelligence Layer.
    """
    intent: IntentType = Field(..., description="The main purpose of the user's message")
    symbol: Optional[str] = Field(None, description="The ticker symbol (e.g., SOL, BTC, ETH)")
    action: Optional[str] = Field(None, description="LONG, SHORT, or CLOSE")
    leverage: Optional[int] = Field(None, description="The intended leverage (1-20x)")
    size_usd: Optional[float] = Field(None, description="The specific dollar amount the user requested")
    
    # Risk Management
    suggested_size_usd: Optional[float] = Field(None, description="The 2% risk calculation recommended by the agent")
    reasoning: Optional[str] = Field(None, description="Professional reasoning for the trade or suggestion")
    
    # Guard Rails & Triggers
    tp_price: Optional[float] = Field(None, description="Calculated or requested take-profit price")
    sl_price: Optional[float] = Field(None, description="Calculated or requested stop-loss price")
    
    # Interactive Flow
    clarification_question: Optional[str] = Field(None, description="The question to ask the user if parameters are missing")

    class Config:
        use_enum_values = True
