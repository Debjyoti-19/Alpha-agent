---
trigger: model_decision
description: when ever creating a file or folder check this for folder structure guide. And check for which Techstack should use.
---

# Pacifica Alpha-Agent — Workspace

---

## Tech Stack

### Frontend
| Tool | Version | Purpose |
|---|---|---|
| Next.js | 14 (App Router) | Core frontend framework, SSE streaming support |
| React | 18 | UI component library |
| Tailwind CSS | 3.4 | Utility-first styling |
| Shadcn/UI | Latest | Pre-built accessible UI components |
| `@solana/wallet-adapter-react` | Latest | Phantom wallet connection |
| `@phantom/react-sdk` | Latest | Phantom-specific hooks and utilities |
| Framer Motion | 11 | Thought process panel animations |
| Lucide React | Latest | Icons |
| `socket.io-client` | 4 | WebSocket connection to Node.js backend |

### Node.js Backend (Proxy & Auth Layer)
| Tool | Version | Purpose |
|---|---|---|
| Node.js | 20 LTS | Runtime |
| Express | 4 | HTTP server |
| `socket.io` | 4 | WebSocket server for frontend relay |
| Mongoose | 8 | MongoDB ODM |
| `dotenv` | 16 | Environment variable management |
| `axios` | 1.6 | Internal HTTP calls to FastAPI |
| `jsonwebtoken` | 9 | Session token signing |

### Python Backend (Intelligence + Execution)
| Tool | Version | Purpose |
|---|---|---|
| Python | 3.11 | Runtime |
| FastAPI | 0.111 | High-performance async API server |
| Uvicorn | 0.29 | ASGI server |
| `groq` | Latest | Groq API client (Llama 3 inference) |
| Pacifica Python SDK | Latest | Core exchange interaction |
| `solders` | 0.21 | Rust-backed Solana keypair (Ed25519 signing) |
| `base58` | 2.1 | Private key encoding/decoding |
| `open-wallet-standard` | Latest | OWS policy engine + key vault |
| `websockets` | 12 | Pacifica WebSocket price feed |
| `redis` | 5 | Redis client for price cache |
| `motor` | 3.4 | Async MongoDB driver |
| Pydantic | 2 | StrategyObject schema validation |
| `python-dotenv` | 1.0 | Environment variable loading |
| `httpx` | 0.27 | Async HTTP client |

### Databases & Infrastructure
| Tool | Purpose |
|---|---|
| MongoDB | User data, strategy logs, audit trail |
| Redis | Live SOL price cache (500ms TTL) |
| Docker + Docker Compose | Local development orchestration |

---

## File Structure

```
pacifica-alpha-agent/
│
├── README.md
├── docker-compose.yml                  # Spins up all services locally
├── .env.example                        # Template for all environment variables
│
├── plan.md                             # Project overview and architecture
├── demo.md                             # Full demo flow script
├── workspace.md                        # This file — tech stack and structure
│
│
├── frontend/                           # Next.js 14 App (Layer 1)
│   ├── package.json
│   ├── tailwind.config.ts
│   ├── next.config.ts
│   ├── tsconfig.json
│   │
│   ├── public/
│   │   └── logo.svg
│   │
│   └── src/
│       ├── app/
│       │   ├── layout.tsx              # Root layout, wallet provider wrapping
│       │   ├── page.tsx                # Landing / Connect Phantom page
│       │   ├── dashboard/
│       │   │   └── page.tsx            # Main chat + dashboard after auth
│       │   └── globals.css
│       │
│       ├── components/
│       │   ├── wallet/
│       │   │   ├── ConnectButton.tsx   # Phantom connect + agent auth flow
│       │   │   └── AuthorizeModal.tsx  # "Set your limits" onboarding modal
│       │   │
│       │   ├── chat/
│       │   │   ├── ChatTerminal.tsx    # Main message input + conversation log
│       │   │   ├── MessageBubble.tsx   # Individual agent/user message
│       │   │   ├── ConfirmCard.tsx     # Trade confirmation card with buttons
│       │   │   └── ThoughtProcess.tsx  # Streaming reasoning panel
│       │   │
│       │   ├── dashboard/
│       │   │   ├── SubAccountCard.tsx  # Live PnL card per strategy
│       │   │   ├── PositionRow.tsx     # Single position display
│       │   │   └── StatusBadge.tsx     # Agent status indicator
│       │   │
│       │   ├── notifications/
│       │   │   └── AlertStrip.tsx      # Top-of-screen watchtower alerts
│       │   │
│       │   └── modals/
│       │       └── TransparencyModal.tsx  # "Why this trade?" breakdown
│       │
│       ├── hooks/
│       │   ├── useAgentSocket.ts       # WebSocket connection to Node backend
│       │   ├── usePositions.ts         # Poll/subscribe to open positions
│       │   └── useWalletAuth.ts        # Phantom connect + session management
│       │
│       ├── lib/
│       │   ├── api.ts                  # Typed fetch wrappers to Node backend
│       │   └── formatters.ts           # Price, PnL, percentage formatters
│       │
│       └── types/
│           ├── strategy.ts             # StrategyObject TypeScript interface
│           └── position.ts             # Position and order type definitions
│
│
├── backend-node/                       # Node.js Proxy + Auth (Express)
│   ├── package.json
│   ├── tsconfig.json
│   │
│   └── src/
│       ├── index.ts                    # Server entrypoint, Socket.IO setup
│       │
│       ├── routes/
│       │   ├── auth.ts                 # Wallet verification, session token issue
│       │   ├── chat.ts                 # Proxies chat messages to FastAPI
│       │   └── positions.ts            # Proxies position queries to FastAPI
│       │
│       ├── middleware/
│       │   ├── verifySession.ts        # JWT session validation
│       │   └── rateLimiter.ts          # Basic rate limiting
│       │
│       ├── socket/
│       │   └── relay.ts                # Relays FastAPI WebSocket events to frontend
│       │
│       ├── models/
│       │   └── User.ts                 # Mongoose schema: wallet, agentKeyRef, policies
│       │
│       └── config/
│           └── db.ts                   # MongoDB connection
│
│
├── backend-python/                     # FastAPI Intelligence + Execution (Layers 2, 3, 4)
│   ├── requirements.txt
│   ├── Dockerfile
│   │
│   ├── main.py                         # FastAPI app entrypoint, router registration
│   │
│   ├── routers/
│   │   ├── chat.py                     # POST /chat — receives message, runs intelligence pipeline
│   │   ├── execute.py                  # POST /execute — runs execution pipeline
│   │   ├── balance.py                  # GET /balance — fetches from Pacifica SDK
│   │   ├── positions.py                # GET /positions — all open positions
│   │   └── close.py                    # POST /close-position — emergency close
│   │
│   ├── intelligence/                   # Layer 2: LLM
│   │   ├── groq_client.py              # Groq API wrapper, system prompt loader
│   │   ├── system_prompt.txt           # The master Groq system prompt
│   │   ├── intent_parser.py            # Extracts StrategyObject from Groq output
│   │   └── strategy_schema.py          # Pydantic model for StrategyObject validation
│   │
│   ├── execution/                      # Layer 3: SDK Execution
│   │   ├── pacifica_client.py          # Pacifica SDK wrapper + initialization
│   │   ├── order_router.py             # Routes market/limit/stop orders to SDK + **Market Sanitization**
│   │   ├── sub_account_manager.py      # create / lookup / fund sub-accounts
│   │   └── watchtower.py               # WebSocket margin monitor + **Rehydration Logic**
│   │
│   ├── security/                       # Layer 4: Keys + Risk
│   │   ├── agent_key_manager.py        # Ed25519 keypair generation, signing logic
│   │   ├── ows_policy_engine.py        # OWS policy checks (leverage, limits, assets)
│   │   └── request_signer.py           # Signs every Pacifica API request payload
│   │
│   ├── db/
│   │   ├── mongo_client.py             # Motor async MongoDB connection
│   │   ├── strategy_repo.py            # CRUD for strategies collection
│   │   └── user_repo.py                # CRUD for users collection
│   │
│   ├── cache/
│   │   └── price_cache.py              # Redis client, get/set SOL price with TTL
│   │
│   └── utils/
│       ├── risk_calculator.py          # Position size, SL/TP math functions
│       └── logger.py                   # Structured logging for audit trail
│
│
└── docs/
    ├── architecture-diagram.png        # High-level system diagram (for pitch deck)
    ├── api-reference.md                # Internal API endpoint reference
    └── pacifica-sdk-notes.md           # Notes on SDK quirks, side values, reduce_only rules
```

---

## Environment Variables

All secrets are stored in `.env` files (never committed to git). The `.env.example` below documents every required variable.

### `backend-python/.env`

```env
# Groq
GROQ_API_KEY=your_groq_api_key_here

# Pacifica
PACIFICA_API_URL=https://api.pacifica.fi/v1
PACIFICA_WS_URL=wss://ws.pacifica.fi

# Agent Key (generated on first run, stored encrypted in production)
# In development: paste base58-encoded private key here
AGENT_PRIVATE_KEY_B58=your_agent_private_key_base58

# OWS
OWS_VAULT_PATH=./security/ows_vault.enc
OWS_VAULT_PASSWORD=your_vault_encryption_password

# Databases
MONGODB_URI=mongodb://localhost:27017/alpha_agent
REDIS_URL=redis://localhost:6379

# Internal
FASTAPI_SECRET=internal_service_secret_for_node_proxy
```

### `backend-node/.env`

```env
# FastAPI internal URL
FASTAPI_URL=http://localhost:8000
FASTAPI_SECRET=internal_service_secret_for_node_proxy

# MongoDB
MONGODB_URI=mongodb://localhost:27017/alpha_agent

# JWT
JWT_SECRET=your_jwt_signing_secret
JWT_EXPIRES_IN=24h

# Server
PORT=3001
```

### `frontend/.env.local`

```env
NEXT_PUBLIC_NODE_BACKEND_URL=http://localhost:3001
NEXT_PUBLIC_SOLANA_NETWORK=devnet
```

---

## Docker Compose (Local Development)

```yaml
version: '3.9'
services:

  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    env_file: ./frontend/.env.local
    depends_on:
      - backend-node

  backend-node:
    build: ./backend-node
    ports:
      - "3001:3001"
    env_file: ./backend-node/.env
    depends_on:
      - backend-python
      - mongo
      
  backend-python:
    build: ./backend-python
    ports:
      - "8000:8000"
    env_file: ./backend-python/.env
    depends_on:
      - mongo
      - redis

  mongo:
    image: mongo:7
    ports:
      - "27017:27017"
    volumes:
      - mongo_data:/data/db

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

volumes:
  mongo_data:
```