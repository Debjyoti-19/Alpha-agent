# Pacifica Alpha-Agent — Project Plan

---

## 1. What Is This Project?

Pacifica Alpha-Agent is an AI-powered autonomous trading agent built on top of the Pacifica perpetual DEX (decentralized exchange) on Solana. It turns natural language — things a person would say in plain English — into real, risk-managed perpetual futures trades executed through Pacifica's institutional-grade matching engine.

The core problem it solves: perpetual futures trading is powerful but brutally complex. Leverage, funding rates, liquidation thresholds, stop-losses, take-profits — most retail traders either don't understand them or make catastrophic mistakes. Institutional desks have quant analysts, risk systems, and automated execution. Retail traders have a confusing interface and a prayer.

Pacifica Alpha-Agent bridges that gap. The user types one sentence. The agent does everything else — it reasons about the intent, checks the wallet balance, calculates a safe position size, creates an isolated sub-account for the strategy, signs the trade using a non-custodial agent key, deploys the orders to Pacifica's matching engine, and then watches the position 24/7 via WebSocket, ready to intervene if market conditions turn dangerous.

The tagline: **"The same agentic execution power that institutional HFT firms use — available to anyone who can type a sentence."**

---

## 2. Detailed Architecture Plan

### 2.1 System Layers Overview

The system has four distinct layers that work together in a pipeline. Each layer has a single, well-defined job, and they communicate through structured interfaces so no single piece can bring down the whole system.

```
┌─────────────────────────────────────────────────────┐
│              LAYER 1: USER INTERFACE                │
│         Next.js Frontend + Phantom Wallet           │
└──────────────────────┬──────────────────────────────┘
                       │ HTTPS / WebSocket
┌──────────────────────▼──────────────────────────────┐
│           LAYER 2: INTELLIGENCE LAYER               │
│         Groq 1.5 Flash + Intent Parser            │
└──────────────────────┬──────────────────────────────┘
                       │ Internal JSON Strategy Object
┌──────────────────────▼──────────────────────────────┐
│           LAYER 3: EXECUTION ENGINE                 │
│      FastAPI + Pacifica Python SDK + WebSockets     │
└──────────────────────┬──────────────────────────────┘
                       │ Signed API Requests
┌──────────────────────▼──────────────────────────────┐
│          LAYER 4: SECURITY & RISK VAULT             │
│     Agent Key Manager + OWS Policy Engine           │
└─────────────────────────────────────────────────────┘
```

---

### 2.2 Layer 1 — User Interface

**Technology:** Next.js 14 (App Router), Tailwind CSS, Shadcn/UI, `@solana/wallet-adapter-react`, Phantom SDK

**What it does:**

The frontend is the user's only interaction point. It is deliberately minimal — a dark terminal-style "Chat-to-Trade" interface inspired by Bloomberg Terminal aesthetics, but approachable to someone who has never traded perps. There are no confusing order books or leverage sliders here.

**Key UI components:**

- **Chat Terminal** — A full-height command input where the user types their trading intent in plain English. Messages appear in a conversation-style log. Includes a special **Safety Alert** state that triggers when a trade is blocked by deterministic guardrails, clearly explaining the violation (e.g., "Leverage limit exceeded").
- **Thought Process Panel** — A collapsible right-side panel showing the agent's live internal reasoning steps as they stream in. This makes the AI feel transparent and trustworthy rather than a black box.
- **Sub-Account Dashboard** — A card-based overview of all active strategies, each mapped to its Pacifica sub-account. Shows live PnL, margin ratio, and current orders.
- **Phantom Connect Modal** — On first load, the user connects their Phantom wallet. The app then presents an "Authorize Agent" screen where the user sets a daily spending limit (e.g., $500 USDC max per day). Signing this authorization is a one-time action that registers the Agent Key with Pacifica.
- **Transparency Log** — Every trade card has a "Why?" button. Clicking it opens a modal showing the exact mathematical reasoning the AI used: balance checked, risk percentage applied, leverage selected, stop-loss calculated.
- **Live Notification Strip** — A thin strip at the top of the screen that shows agent alerts (e.g., "SOL dropped 3.2% — monitoring your stop-loss at $138").

**Connection to Layer 2:**

When the user submits a message in the chat terminal, the frontend sends a POST request to the Node.js backend (which acts as a proxy), which forwards the message plus the user's public key and current session context to the FastAPI intelligence service. Responses stream back via Server-Sent Events (SSE) so the thought process panel fills in real-time.

---

### 2.3 Layer 2 — Intelligence Layer

**Technology:** Google Groq 1.5 Flash API, custom System Prompt, JSON Schema validation (Pydantic), Python

**What it does:**

This is the brain. It takes the user's raw natural language and produces a validated, structured `StrategyObject` JSON that the execution engine can act on without ambiguity.

**The System Prompt:**

The Gemini instance is initialized with a carefully engineered system prompt that does three things:

1. Teaches it the Pacifica SDK's vocabulary — what `side='bid'` means, what `reduce_only=True` does, how sub-accounts work, what leverage limits exist.
2. Gives it a risk framework — it is instructed to always check the wallet balance before proposing any position size, to default to a 2% risk-per-trade rule if the user doesn't specify, and to refuse trades that would exceed the user-defined daily spending limit.
3. Defines its output format — it must respond with two parts: a human-readable explanation (which streams to the UI) and a machine-readable `StrategyObject` JSON block.

**The Intent Parsing Flow:**

```
User message arrives
        ↓
Gemini receives: [System Prompt] + [Wallet Balance from SDK] + [Current SOL Price from WebSocket] + [User Message]
        ↓
Gemini reasons through:
  - What action? (long, short, close, hedge)
  - What asset? (SOL-PERP, ETH-PERP, etc.)
  - What leverage? (stated or default 3x)
  - What size? (stated, or 2% of balance calculation)
  - What conditions? (entry price, stop-loss, take-profit)
  - Is anything missing? (if so, fetch from SDK and propose)
        ↓
Gemini outputs:
  Part A → Human explanation (streamed to chat UI)
  Part B → StrategyObject JSON (sent to execution engine)
```

**The StrategyObject Schema:**

```json
{
  "intent": "LONG_SOL_MOMENTUM",
  "asset": "SOL-PERP",
  "side": "bid",
  "leverage": 5,
  "size_usdc": 120,
  "entry_type": "market",
  "entry_price": null,
  "stop_loss_pct": -2.0,
  "stop_loss_price": 141.10,
  "take_profit_pct": 6.0,
  "take_profit_price": 157.87,
  "sub_account_name": "SOL_BULL_5X",
  "risk_check_passed": true,
  "daily_limit_remaining": 380,
  "reasoning_summary": "User balance $1200. 2% risk = $24 max loss. At 5x leverage on SOL at $148.20, position size of $120 with SL at $141.10 gives exactly $24 max loss."
}
```

**Missing Information Handling:**

If the user doesn't specify amount, the agent does not guess. It calls `get_balance()` from the SDK, computes a safe suggested size based on the risk framework, and presents it to the user as a confirmation step before executing. This means the agent never fires an order the user didn't explicitly or implicitly approve.

**Connection to Layer 3:**

Once the user confirms (by typing "yes", "confirm", or clicking the Confirm button in the UI), the validated `StrategyObject` is passed directly to the FastAPI execution engine via an internal HTTP call.

---

### 2.4 Layer 3 — Execution Engine

**Technology:** Python 3.11, FastAPI, Pacifica Python SDK, `solders` (Ed25519 keypair), WebSockets, Redis (price cache), MongoDB (strategy logs)

**What it does:**

This is the hands. It takes the `StrategyObject` from the intelligence layer and turns it into real on-chain actions through the Pacifica SDK. It also maintains the persistent WebSocket connection to Pacifica for live price and margin monitoring.

**FastAPI Endpoints:**

| Endpoint | Method | Purpose |
|---|---|---|
| `/execute` | POST | Receives StrategyObject, runs full execution pipeline |
| `/balance` | GET | Returns user's current Pacifica balance |
| `/positions` | GET | Returns all open positions across sub-accounts |
| `/close-position` | POST | Closes a specific position immediately |
| `/ws/monitor` | WebSocket | Streams live price updates and margin alerts to the frontend |

**The Execution Pipeline (step-by-step for a new Long trade):**

**Step 1 — Risk Guardrail Check**

Before touching the SDK, the execution engine runs a hard-coded Risk Guardrail validator. This is not the LLM — this is deterministic Python logic that cannot be overridden by prompt injection or LLM hallucination.

Checks performed:
- Is leverage within the user's allowed maximum? (e.g., user set 10x max, LLM proposed 5x → pass)
- Is the size within the daily spending limit?
- Does the account have sufficient free margin?
- Is there already an open position on this asset that would be doubled?

If any check fails, the trade is rejected before it reaches the API. The rejection reason is sent back to Gemini, which then explains to the user in plain language why the trade was blocked.

**Step 2 — Sub-Account Creation**

```python
sub_account_id = client.create_sub_account(name=strategy_object.sub_account_name)
# e.g., creates "SOL_BULL_5X" sub-account on Pacifica
```

Each strategy lives in its own isolated sub-account. If this sub-account name already exists (for a continuation of a strategy), the engine skips creation. The isolation means a liquidation event on one strategy cannot affect funds in another.

**Step 3 — Fund Transfer**

```python
client.transfer_to_sub_account(
    sub_account_id=sub_account_id,
    amount_usdc=strategy_object.size_usdc
)
```

Only the exact USDC needed for this strategy is moved from the main account to the sub-account. The rest of the user's funds remain untouched.

**Step 4 — Leverage Configuration**

```python
client.update_leverage(
    market=strategy_object.asset,
    leverage=strategy_object.leverage,
    sub_account_id=sub_account_id
)
```

**Step 4.5 — Market Precision Sanitization**

Before placing any order, the engine "sanitizes" the inputs to match Pacifica's specific market rules. Even if the LLM suggests high-precision numbers, this deterministic layer rounds them:
- **Price Ticks:** Rounds the entry/SL/TP prices to the nearest valid interval (e.g., $0.01 for SOL).
- **Lot Sizes:** Rounds the position size to the nearest valid increment (e.g., 0.1 SOL).

**Step 5 — Order Placement**

For a market entry:
```python
entry_order = client.create_market_order(
    market=strategy_object.asset,
    side=strategy_object.side,            # 'bid' for long, 'ask' for short
    size=strategy_object.size_usdc,
    sub_account_id=sub_account_id
)
```

For a limit entry (when user specifies an entry price):
```python
entry_order = client.create_limit_order(
    market=strategy_object.asset,
    side=strategy_object.side,
    size=strategy_object.size_usdc,
    price=strategy_object.entry_price,
    sub_account_id=sub_account_id
)
```

**Step 6 — Stop-Loss and Take-Profit Deployment**

```python
# Stop-loss — reduce_only=True is CRITICAL to prevent flipping to a short
client.create_stop_order(
    market=strategy_object.asset,
    side='ask',                           # opposite side to close long
    trigger_price=strategy_object.stop_loss_price,
    reduce_only=True,
    sub_account_id=sub_account_id
)

# Take-profit
client.create_take_profit_order(
    market=strategy_object.asset,
    side='ask',
    trigger_price=strategy_object.take_profit_price,
    reduce_only=True,
    sub_account_id=sub_account_id
)
```

**Step 7 — Confirmation and Logging**

The SDK response (fill price, order ID, timestamp) is logged to MongoDB and returned to the frontend as a structured confirmation message. Gemini receives the confirmation and formats a human-readable response for the chat UI.

**The Watchtower (WebSocket Monitor):**

After execution, the engine subscribes to Pacifica's WebSocket feed for the relevant asset and sub-account. A background async task monitors:

- Current margin ratio — if it drops below 20%, a "Danger Zone" alert is sent to the frontend.
- Stop-loss trigger proximity — if the price is within 1% of the stop-loss, a warning is sent.
- Funding rate — if the funding rate becomes unusually high (e.g., above 0.05%), Gemini is triggered to notify the user and optionally propose a hedge.

The Watchtower runs as long as there are open positions. When all positions are closed (by SL, TP, or manual close), the WebSocket subscription is released.

**Watchtower Rehydration (Persistence):**

To ensure the agent remains persistent across server restarts, the engine includes a rehydration routine:
1. On startup, the engine queries MongoDB for all strategies marked as `active`.
2. It calls the Pacifica SDK to verify the current status of these positions on-chain.
3. It automatically resumes WebSocket price monitoring for any position that is still live. 
This ensures the "Watchtower" never sleeps, even if the backend process blips.

---

### 2.5 Layer 4 — Security & Risk Vault

**Technology:** `solders` (Rust-backed Python library for Solana keypairs), Ed25519 signing, Open Wallet Standard (OWS) Python SDK, `.env` vault for hackathon / HSM in production

**What it does:**

This layer handles the sensitive parts: generating the agent's trading key, signing every request sent to Pacifica's API, and enforcing the policy guardrails the user set during onboarding.

**The Agent Key Architecture:**

When the user first connects via Phantom and clicks "Authorize Agent," the following happens:

1. The Python backend generates a fresh Ed25519 keypair using `solders`.
2. The Agent Public Key is registered with Pacifica under the user's main wallet.
3. The user signs a one-time authorization transaction via Phantom that says: "This agent key is allowed to trade on my behalf with these limits."
4. The Agent Private Key is stored encrypted in the backend vault (environment variable for hackathon, OWS encrypted vault for production).
5. From this point on, every order sent to Pacifica is signed by the Agent Key — Phantom never needs to pop up again.

**Request Signing:**

Every API call to Pacifica is signed with the Agent Key:

```python
payload = {
    "account": user_main_wallet_pubkey,
    "market": "SOL-PERP",
    "side": "bid",
    "size": 120,
    "leverage": 5,
    "timestamp": int(time.time() * 1000)   # replay attack prevention
}

message = json.dumps(payload, separators=(',', ':')).encode('utf-8')
signature = agent_keypair.sign_message(message)

headers = {
    "X-Pacifica-Signature": str(signature),
    "X-Pacifica-Agent": str(agent_keypair.pubkey())
}
```

**OWS Policy Engine:**

The OWS layer sits as a middleware between the intelligence layer's `StrategyObject` and the execution engine's SDK calls. It checks the proposed trade against the user's registered policies:

| Policy | Example |
|---|---|
| Max leverage | Never exceed 10x regardless of what LLM proposes |
| Daily spend limit | Maximum $500 USDC per 24-hour window |
| Allowed assets | Only SOL-PERP and ETH-PERP |
| Auto-close on loss | Close sub-account if PnL drops below -20% |

Policies are set once during onboarding and stored in MongoDB. They are enforced by the Python guardrail, not by the LLM — which means they cannot be bypassed by clever prompting.

---

### 2.6 Data Flow — End to End

Here is the complete journey from a user's message to a confirmed trade:

```
User types: "I'm bullish on SOL. 5x long, don't risk more than 2% of my balance."
         │
         ▼
[Frontend] Sends message + user pubkey to Node.js proxy
         │
         ▼
[Node.js Proxy] Forwards to FastAPI /chat endpoint
         │
         ▼
[FastAPI] Calls Pacifica SDK: get_balance() → $1,200 USDC
          Calls WebSocket price cache: SOL = $148.20
         │
         ▼
[Gemini] Receives: message + balance ($1,200) + SOL price ($148.20)
         Reasons: 2% of $1,200 = $24 max loss
                  At 5x leverage: position size = $120 USDC
                  Stop-loss at $141.10 → $24 loss if hit ✓
         Outputs: Human explanation streamed to UI
                  StrategyObject JSON produced
         │
         ▼
[UI] Thought Process Panel fills with reasoning steps
     User sees confirmation card: "5x SOL Long, $120, SL $141.10, TP $157.87 — Confirm?"
         │
User clicks Confirm
         │
         ▼
[OWS Policy Engine] Checks: 5x ≤ 10x max ✓, $120 ≤ $500 daily limit ✓, SOL-PERP allowed ✓
         │
         ▼
[Execution Engine]
  → create_sub_account("SOL_BULL_5X")
  → transfer_to_sub_account($120)
  → update_leverage(5x)
  → create_market_order(side='bid', size=120) → Filled at $148.22
  → create_stop_order(trigger=$141.10, reduce_only=True)
  → create_take_profit_order(trigger=$157.87, reduce_only=True)
         │
         ▼
[Pacifica Matching Engine] Confirms order fills
         │
         ▼
[FastAPI] Logs to MongoDB, starts Watchtower WebSocket subscription
         │
         ▼
[Gemini] Receives fill confirmation, formats response
         │
         ▼
[Frontend] Chat shows: "Done. Opened 5x SOL Long at $148.22. SL at $141.10, TP at $157.87.
                        I'm watching this position and will alert you if it approaches danger."
           Sub-Account Dashboard card appears showing live PnL
```

---

### 2.7 Database Schema

**MongoDB Collections:**

`users` — stores wallet public key, agent key reference (NOT the private key), OWS policy settings, daily spend tracking.

`strategies` — stores every StrategyObject that was executed, with timestamps, fill prices, sub-account IDs, and current status (active, closed_by_tp, closed_by_sl, closed_manually).

`logs` — full audit trail of every SDK call made, every guardrail check run, and every Gemini reasoning step, for the Transparency Log feature.

**Redis:**

Used purely for caching live price data from the Pacifica WebSocket feed. Price is cached with a 500ms TTL. This prevents the Gemini prompt from receiving stale prices and avoids hammering the WebSocket on every chat message.

---

### 2.8 Connection Map (How Every Piece Talks to Every Other)

```
Phantom Wallet ←──── User (browser extension)
      │
      │  (one-time authorization signature)
      ▼
Node.js Backend (Express)
      │  auth check, session management
      ├──────────────────────────────────────► MongoDB (user sessions, strategy logs)
      │
      ▼
FastAPI Python Backend
      │
      ├── Groq API ──────────────────────── Google Cloud (LLM inference)
      │       ↑
      │   (context: balance, price, history)
      │
      ├── Pacifica Python SDK ─────────────── Pacifica Exchange API (REST)
      │       ↑ signed with Agent Key
      │
      ├── Pacifica WebSocket ──────────────── Pacifica Exchange (live feed)
      │       ↓ streamed to frontend
      │
      ├── Redis ───────────────────────────── Price cache (500ms TTL)
      │
      └── OWS Policy Vault ────────────────── Encrypted Agent Key + user policies
```