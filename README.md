# IBM AI Nutrition Agent

#Done under the IBM Campus Training Session
**Production-ready AI Nutrition Agent for IBM Hackathon**
Powered by IBM watsonx.ai · Granite Models · RAG · IBM Orchestrate

---

## Quick Start

### Prerequisites
- Docker & Docker Compose
- IBM Cloud account with watsonx.ai access
- IBM Watson Speech-to-Text service
- IBM Cloud Object Storage bucket

### 1. Configure Environment
```bash
cp .env.example .env
# Edit .env with your IBM Cloud credentials
```

### 2. Start All Services
```bash
docker-compose up -d
```

### 3. Ingest RAG Knowledge Base
```bash
# Wait for Milvus to be healthy, then:
docker-compose exec api python -m scripts.ingest_pipeline --source all
docker-compose exec api python -m scripts.seed_food_db
```

### 4. Open the App
- **Frontend:** http://localhost:3000
- **API Docs:** http://localhost:8000/docs
- **API ReDoc:** http://localhost:8000/redoc

---

## Development (without Docker)

### Backend
```bash
# Create virtual environment
python -m venv .venv
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # Linux/Mac

pip install -r requirements.txt

# Start services (PostgreSQL, Redis, Milvus) separately
# Then run:
uvicorn backend.main:app --reload --port 8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev   # http://localhost:3000
```

---

## Project Structure

```
nutrition-agent/
├── backend/
│   ├── main.py               # FastAPI app entry point
│   ├── config.py             # Settings (env vars)
│   ├── api/routers/          # REST API endpoints
│   │   ├── profile.py        # Auth + user profile
│   │   ├── diet.py           # Meal plan generation
│   │   ├── food.py           # Food logging
│   │   ├── nutrition.py      # Nutrition search & analysis
│   │   ├── dashboard.py      # Dashboard data
│   │   ├── history.py        # Meal history & reports
│   │   └── agents.py         # AI chat + WebSocket
│   ├── agents/
│   │   ├── router.py         # Intent detection + routing
│   │   ├── nutrition_agent.py# Nutrition Q&A via RAG
│   │   ├── diet_agent.py     # Meal plan generation
│   │   ├── health_agent.py   # Disease-aware advisory
│   │   └── log_agent.py      # Meal parsing & feedback
│   ├── rag/
│   │   ├── retrieve.py       # Vector search pipeline
│   │   └── prompts.py        # All Granite prompt templates
│   ├── db/
│   │   ├── models.py         # SQLAlchemy ORM models
│   │   └── session.py        # Async DB session factory
│   ├── models/
│   │   └── schemas.py        # Pydantic v2 request/response schemas
│   └── services/
│       ├── watsonx_client.py # IBM watsonx.ai + Granite client
│       ├── milvus_client.py  # Milvus vector DB client
│       ├── redis_client.py   # Redis cache + pub/sub
│       ├── auth.py           # JWT auth
│       ├── stt_client.py     # IBM Watson STT
│       └── cos_client.py     # IBM Cloud Object Storage
├── frontend/
│   └── src/
│       ├── App.jsx           # Router setup
│       ├── pages/            # Dashboard, Chat, MealLog, MealPlan, Profile, History, Login, Onboard
│       ├── components/       # Layout (sidebar)
│       ├── context/          # AuthContext
│       └── services/api.js   # Axios API client
├── scripts/
│   ├── ingest_pipeline.py    # RAG data ingestion (USDA/WHO/NIH/IFCT)
│   └── seed_food_db.py       # Seed food_database table
├── langflow/
│   └── nutrition_flow.json   # Importable Langflow workflow
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── .env.example
```

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/users/register` | Register new user |
| POST | `/api/v1/users/login` | Login, get JWT |
| POST | `/api/v1/users/onboard` | Full onboarding (user + profile) |
| GET/PUT | `/api/v1/users/profile` | Get/update health profile |
| POST | `/api/v1/diet/recommend` | Generate meal plan |
| GET | `/api/v1/diet/plan/{date}` | Get plan for date |
| POST | `/api/v1/food/log` | Log a meal (text/image/voice) |
| GET | `/api/v1/food/log/{date}` | Get meals for date |
| GET | `/api/v1/nutrition/search` | Search nutrition data |
| POST | `/api/v1/nutrition/analyze` | Analyze food list |
| GET | `/api/v1/dashboard/summary` | Today's macro summary |
| GET | `/api/v1/dashboard/trends` | 7-day weight/calorie trends |
| POST | `/api/v1/dashboard/water` | Log water intake |
| POST | `/api/v1/dashboard/weight` | Log weight |
| GET | `/api/v1/history/meals` | Paginated meal history |
| GET | `/api/v1/history/reports` | Weekly progress report |
| POST | `/api/v1/agents/chat` | AI chat (all agents) |
| GET | `/api/v1/agents/feedback` | Daily AI feedback |
| WS | `/api/v1/agents/ws/dashboard/{user_id}` | Live dashboard updates |

---

## IBM Services Used

| Service | Purpose |
|---------|---------|
| **IBM watsonx.ai** | Granite LLM inference, embeddings |
| **IBM Granite 13B** | Meal plans, nutrition Q&A, food analysis |
| **IBM Granite 34B** | Disease advisory (deep reasoning) |
| **IBM Granite 3B** | Fast intent detection |
| **slate-125m-rtrvr** | Text embeddings for RAG |
| **IBM Watson STT** | Voice meal logging |
| **IBM Cloud Object Storage** | Meal image storage |
| **IBM Code Engine** | Container deployment |
| **IBM API Connect** | API gateway |
| **IBM Instana** | Monitoring |
| **watsonx.governance** | Guardrails + AI bias monitoring |

---

## RAG Knowledge Sources

- **USDA FoodData Central** — Nutrient values for 800,000+ foods
- **WHO Dietary Guidelines** — Global health standards
- **NIH Supplement Facts** — Vitamins, minerals, interactions
- **IFCT/FSSAI** — Indian Food Composition Tables

---

## Multi-Agent Architecture

```
User Input
    │
    ▼
Intent Detector (Granite 3B) — fast classification
    │
    ▼
Agent Router
    ├── nutrition_qa     → Nutrition Knowledge Agent (Granite 13B + RAG)
    ├── meal_plan        → Diet Recommendation Agent (Granite 13B + RAG)
    ├── health_advisory  → Health Advisory Agent     (Granite 34B + RAG)
    └── food_log         → Food Log & Feedback Agent (Granite 13B + Vision)
    │
    ▼
Response Validator (Pydantic schema enforcement)
    │
    ▼
Dashboard Event Publisher (Redis pub/sub → WebSocket)
```
