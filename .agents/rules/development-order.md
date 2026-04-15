---
trigger: manual
---

Development Order (Build Sequence)
The recommended order to build the project, designed so each step produces something testable:
Phase 1 — Foundation
Set up Docker Compose with MongoDB and Redis running. Initialize FastAPI with a single /health endpoint. Initialize Express with a /health endpoint. Verify both are reachable.
Phase 2 — Agent Key + Signing
Implement agent_key_manager.py. Generate a keypair. Implement request_signer.py. Write a test that signs a dummy payload and verifies the signature locally.
Phase 3 — Pacifica SDK Connection
Implement pacifica_client.py. Call get_balance() against Pacifica Testnet. Verify the real balance comes back. This proves your SDK connection is live.
Phase 4 — Execution Pipeline
Implement sub_account_manager.py, order_router.py. **Implement market rule sanitization (rounding prices to ticks and sizes to lots).** Place a real market order on Testnet. Verify it appears in the Pacifica dashboard. Implement stop-loss and take-profit placement.
Phase 5 — Intelligence Layer
Write system_prompt.txt. Implement groq_client.py. Implement intent_parser.py and strategy_schema.py. Test with hardcoded messages: "Long SOL 5x 2% risk" → verify StrategyObject is correctly structured and validated.
Phase 6 — Security Layer
Implement ows_policy_engine.py. Write unit tests for each guardrail check (leverage, daily limit, allowed assets). Verify rejection messages propagate correctly back to the LLM layer.
Phase 7 — Watchtower
Implement watchtower.py. Subscribe to Pacifica WebSocket. **Implement rehydration logic (scan DB and resume monitoring active positions on startup).** Verify margin alerts fire correctly when margin ratio drops in test conditions.
Phase 8 — Node.js Proxy
Wire up Express routes to FastAPI. Implement JWT session handling. Test end-to-end: frontend message → Node.js → FastAPI → Groq → Execution.
Phase 9 — Frontend
Build ConnectButton + AuthorizeModal. Build ChatTerminal + ThoughtProcess panel. Build SubAccountCard dashboard. Build TransparencyModal. Wire to backend via useAgentSocket hook.
Phase 10 — Demo Polish
Add the terminal log pane (raw JSON visible during demo). Add AlertStrip component for Watchtower alerts. Test full demo flow end-to-end. Record contingency clips as backup.
Share