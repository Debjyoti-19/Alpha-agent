# Pacifica Alpha-Agent — Demo Flow

> **Target duration:** 4 minutes 30 seconds  
> **Environment:** Pacifica Testnet (live API, real SDK calls, real sub-accounts)  
> **Screen layout:** Split view — left side is the Alpha-Agent app, right side is the official Pacifica Exchange dashboard (to prove real integration)

---

## Pre-Demo Setup Checklist

Before the presentation begins, ensure the following are ready:

- Pacifica Testnet account funded with 1,200 USDC
- Phantom wallet installed in Chrome, connected to Devnet/Testnet
- Agent Key already generated and stored (skip the keygen during demo — show it was done in setup)
- SOL-PERP price feed live and visible on the right-side Pacifica panel
- Terminal log window visible in a small pane beneath the app (shows raw JSON calls to the API)
- Redis, FastAPI, and Node.js servers running locally
- MongoDB populated with one prior strategy (to show the Sub-Account Dashboard isn't empty on load)
- Browser zoom at 90% so both panels fit on screen

---

## Scene 0 — The Opening (0:00 – 0:20)

**What's on screen:** Black screen, then the Alpha-Agent app fades in. No login prompt visible yet.

**Presenter says:**

> "Perpetual futures are the most powerful trading instrument in crypto. They're also the most dangerous for retail users. A single missed stop-loss, a wrong leverage setting, an unexpected funding rate spike — and your position is gone. Institutional desks have automated risk systems for this. Retail traders don't. Until now."

**Action:** The Alpha-Agent UI appears in full. Dark terminal aesthetic, clean, minimal.

> "This is Pacifica Alpha-Agent. It gives anyone the reasoning power of a quantitative analyst and the execution speed of an HFT desk — using nothing but plain English."

---

## Scene 1 — Wallet Connection & Agent Authorization (0:20 – 1:00)

**What's on screen:** The app shows a centered "Connect Phantom" button.

**Action:** Presenter clicks "Connect Phantom." The Phantom extension pops up. Presenter approves.

**What happens next (visible in app):**

The app transitions to an "Authorize Agent" screen showing:

```
Agent Authorization

The Alpha-Agent will trade on your behalf using a non-custodial
Agent Key — your master seed phrase is never shared.

Set your limits:
  Daily Spend Limit:     $500 USDC
  Max Leverage Allowed:  10x
  Allowed Markets:       SOL-PERP, ETH-PERP

[Sign Authorization via Phantom]
```

**Presenter says:**

> "The first thing we do is authorize the agent — not by handing it our private key, but by creating a limited-access Ed25519 Agent Key. This key can only execute trades up to the limits I set. Even if someone compromised our server, they couldn't exceed these rules. We're using the Open Wallet Standard for key management."

**Action:** Presenter clicks "Sign Authorization." Phantom pops up with a sign-message request (no SOL spent, just a signature). Presenter approves.

**App response:**

```
Agent Status: ONLINE
Wallet: 7xK3...mQ9R
Daily Limit: $500 USDC remaining
Authorized Markets: SOL-PERP, ETH-PERP
```

**Terminal log pane shows:**

```json
[AUTH] Agent keypair generated: pubkey=AgentKey9x2...
[AUTH] Agent key registered with Pacifica: status=200
[SDK] get_balance() → $1,200.00 USDC
```

**Presenter says:**

> "The agent just checked our real Pacifica balance — $1,200 USDC. It's connected and ready."

---

## Scene 2 — First Trade: The Intent Parser in Action (1:00 – 2:00)

**What's on screen:** The chat terminal is now active. The cursor blinks.

**Presenter types into the chat (slowly, so audience can read):**

```
I'm bullish on Solana because of the upcoming Breakpoint event. Set up 
a 5x long but don't risk more than 2% of my total balance.
```

**Presenter says:**

> "I'm giving the agent a high-level intent — no price, no exact size. Watch what it does."

**The Thought Process Panel slides open on the right (live streaming):**

```
[Reasoning]
→ Fetching SOL-PERP price from Pacifica WebSocket...  $148.20
→ Fetching wallet balance from Pacifica SDK...         $1,200.00
→ User requested: 2% risk maximum
→ Calculating: 2% of $1,200 = $24.00 max loss
→ At 5x leverage: position size = $120 USDC
→ Entry at market: $148.20
→ Stop-loss: $148.20 × (1 - 2%/5x) = $141.10
→ Take-profit: $148.20 × (1 + 6%/5x) = $157.87
→ Risk/reward ratio: 1:3 ✓
→ OWS Policy check: 5x ≤ 10x max ✓, $120 ≤ $500 daily limit ✓
→ Strategy ready for confirmation.
```

**Terminal log pane shows the actual SDK call being prepared:**

```json
[SDK] get_balance() → 1200.00
[WEBSOCKET] SOL-PERP price → 148.20
[LLM] StrategyObject generated:
{
  "asset": "SOL-PERP",
  "side": "bid",
  "leverage": 5,
  "size_usdc": 120,
  "stop_loss_price": 141.10,
  "take_profit_price": 157.87
}
[GUARDRAIL] All checks passed ✓
```

**The chat UI shows the agent's response:**

```
Alpha-Agent:
I've prepared your SOL position. Here's the strategy:

  Entry:      Market order at ~$148.20
  Size:       $120 USDC (5x leverage = $600 exposure)
  Stop-loss:  $141.10  (max loss = $24, exactly 2% of your balance)
  Take-profit: $157.87 (profit = $72 if hit, 6% gain)
  Risk/Reward: 1:3

I'll open this in a dedicated "SOL_BULL_5X" sub-account so this 
strategy can't affect your other funds.

[Confirm Trade]  [Modify]  [Cancel]
```

**Presenter says:**

> "It didn't just guess an amount. It fetched our real balance, applied a 2% risk rule, calculated the exact stop-loss price, and checked it against our daily policy limit. This is quantitative position sizing, available to anyone. I'll confirm."

---

## Scene 3 — Execution & Sub-Account Flex (2:00 – 2:50)

**Action:** Presenter clicks "Confirm Trade."

**The terminal log pane lights up (this is the money shot — show it clearly):**

```
[SDK] create_sub_account(name="SOL_BULL_5X") → id=42 ✓
[SDK] transfer_to_sub_account(id=42, amount=120 USDC) → ✓
[SDK] update_leverage(market=SOL-PERP, leverage=5, sub_account=42) → ✓
[SDK] create_market_order(side='bid', size=120, sub_account=42)
      → FILLED at $148.22, order_id=PAC-88821
[SDK] create_stop_order(trigger=141.10, reduce_only=True) → ✓
[SDK] create_take_profit_order(trigger=157.87, reduce_only=True) → ✓
[WS] Watchtower subscribed to SOL-PERP margin feed for sub_account=42
```

**Simultaneously:** Point to the right-side Pacifica Exchange dashboard — it updates live, showing:

- A new sub-account "SOL_BULL_5X" has appeared
- An open long position on SOL-PERP
- Two pending orders (SL and TP) attached to the position

**The chat UI shows:**

```
Alpha-Agent:
Done. Your 5x SOL Long is live.

  Filled at:    $148.22
  Sub-account:  SOL_BULL_5X (isolated — your other funds are safe)
  Stop-loss:    Active at $141.10
  Take-profit:  Active at $157.87
  Watchtower:   ON — I'm monitoring this position 24/7.

[View Position]  [Why this trade?]
```

**Presenter says:**

> "Every SDK call you saw in that log is real. The sub-account was created live. The order hit Pacifica's matching engine. The stop-loss and take-profit are sitting on the order book right now. And notice — the take-profit uses `reduce_only=True`, so it can never accidentally flip into a short position. That's an institutional-grade detail most bots get wrong."

---

## Scene 4 — Transparency Log (The "Why?" Button) (2:50 – 3:15)

**Action:** Presenter clicks "Why this trade?" on the trade confirmation card.

**A modal opens showing:**

```
Transparency Report — SOL_BULL_5X

Wallet balance at decision time:     $1,200.00 USDC
Risk percentage requested:           2%
Max loss allowed:                    $24.00 USDC
SOL-PERP price at execution:         $148.20
Leverage selected:                   5x

Position size calculation:
  Max loss / (leverage × entry price) = position USDC size
  $24 / (5 × $148.20 × ...) → $120 USDC collateral
  Effective exposure: $600 USDC (5x)

Stop-loss calculation:
  Entry × (1 - max_loss_pct / leverage)
  $148.20 × (1 - 0.02 / 5) = $141.10

Take-profit calculation:
  Entry × (1 + 3× max_loss_pct / leverage)
  $148.20 × (1 + 0.06 / 5) = $157.87

OWS Policy checks:
  Leverage (5x) ≤ User maximum (10x)    ✓
  Size ($120) ≤ Daily limit ($500)       ✓
  Asset (SOL-PERP) in allowed list       ✓
  Margin sufficient                      ✓
```

**Presenter says:**

> "Every decision is auditable. This isn't a black box — it's a glass box. The agent shows its math. Judges, investors, risk managers — this is what a professional tool looks like."

---

## Scene 5 — Watchtower & Safety Intervention (3:15 – 4:00)

**Setup:** Presenter has pre-arranged for the SOL price to be manually set to drop toward the stop-loss on testnet (or uses a price simulation endpoint).

**What happens:** The notification strip at the top of the app flashes amber:

```
⚠ Volatility Alert — SOL dropped 2.8% in 4 minutes
   Current price: $144.10 | Stop-loss at: $141.10 (2.1% away)
   Margin ratio: 22% — approaching caution zone
```

**The agent sends a chat message unprompted:**

```
Alpha-Agent:
SOL is dropping fast. Your stop-loss at $141.10 is now 2.1% away.
Your margin ratio is 22% — I'll automatically trigger the stop-loss 
if the price reaches $141.10.

Would you like me to:
  [Tighten Stop-loss to $143]  [Add a Hedge Short]  [Close Now]  [Hold]
```

**Presenter says:**

> "I didn't ask it anything. The Watchtower detected the price drop via the live WebSocket feed and proactively reached out. It's offering options — not making unilateral decisions. The user stays in control. The agent stays awake."

**Action:** Presenter clicks "Hold." The agent responds:

```
Alpha-Agent:
Understood. Holding position. I'll continue monitoring and alert you 
immediately if the margin ratio drops below 15%.
```

---

## Scene 6 — The Close (4:00 – 4:30)

**What's on screen:** The Sub-Account Dashboard card for SOL_BULL_5X.

**Action:** Presenter manually closes the position by typing:

```
Close the SOL_BULL_5X position now.
```

**Agent responds:**

```
Alpha-Agent:
Closing your SOL_BULL_5X position at market.
```

**Terminal log:**

```
[SDK] create_market_order(side='ask', reduce_only=True, sub_account=42)
      → FILLED at $144.30, order_id=PAC-88850
[SDK] cancel_all_orders(sub_account=42) → SL and TP cancelled ✓
[WS] Watchtower unsubscribed from sub_account=42
```

**Final chat message:**

```
Alpha-Agent:
Position closed at $144.30. 

  Entry:    $148.22
  Exit:     $144.30
  PnL:      -$16.20 (well within your $24 maximum risk)
  
Sub-account SOL_BULL_5X is now idle. Your main account is untouched.
The stop-loss protected you — even in a volatile move, you lost 
$16.20, not your entire balance.
```

**Presenter says:**

> "The stop-loss did its job. The loss was $16.20 — less than the $24 maximum we set. The main account never moved. The sub-account absorbed the loss and protected everything else. That's the architecture."

---

## Closing Pitch (4:30 – 4:45)

**Switch to a clean architecture slide or the terminal overview.**

**Presenter says:**

> "We built this end to end using the Pacifica Python SDK — sub-accounts, agent keys, order placement, WebSocket feeds. Every API call you saw was real. The intelligence layer uses Groq 1.5 Flash to parse human intent into institutional-grade execution logic. The security layer uses the Open Wallet Standard so the agent never touches your master key. And the risk layer enforces your personal limits in hard-coded Python — not AI, not vibes.

> This is what we call the Intent-to-Execution Engine. And it runs on Pacifica."

---

## Demo Contingency Notes

**If the Pacifica API is slow during execution:**  
Pre-recorded terminal logs can be played back while explaining. The key is the Pacifica dashboard on the right showing real sub-accounts — point to that as proof of live integration.

**If Phantom signing takes too long:**  
Pre-authorize the agent before the demo starts. Begin at Scene 2 and explain the authorization was done in setup. Judges do not need to see the signing ceremony.

**If Gemini response is slow:**  
The streaming thought process panel helps here — even if the full response takes 3 seconds, the panel filling in real-time keeps the audience engaged. No dead silence.

**If a question is asked about the self-correcting agent (order rejection):**  
Demonstrate this by submitting a trade that exceeds the leverage limit: type "100x long SOL" and show the guardrail rejecting it before it reaches the API, with the agent explaining why.