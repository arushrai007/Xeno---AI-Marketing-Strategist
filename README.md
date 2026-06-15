# Xeno AI Marketing Strategist

## What This Is
An AI-native marketing platform. Not a CRM. Not a chatbot.
A marketer enters a business goal → AI agent analyzes data, creates Shopper DNA clusters,
recommends campaigns, generates messages, launches them, tracks callbacks, and gives strategic recommendations.

## Architecture
- **Backend**: Python FastAPI (port 8000) — AI agent, REST API, callback receiver
- **Channel Service**: Python FastAPI (port 8001) — Stubbed messaging, async callbacks  
- **Frontend**: React + Vite (port 5173) — Goal input, agent step visualization, live dashboard
- **Database**: SQLite (dev) / PostgreSQL (prod) via SQLAlchemy async

## Quick Start
```bash
# 1. Backend
cd backend
cp .env.example .env
# Add ANTHROPIC_API_KEY to .env
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# 2. Channel Service (new terminal)
cd channel-service
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8001

# 3. Frontend (new terminal)
cd frontend
npm install
npm run dev
```

## First Run
1. Open http://localhost:5173
2. Click "Load Demo Data" to seed 200 customers
3. Type a goal: "Increase repeat purchases by 15%"
4. Watch the AI agent work step by step
5. See live callbacks updating the dashboard

## Key Files to Know
- `backend/app/agents/marketing_agent.py` — The AI agent with tool calling
- `backend/app/api/routes/receipts.py` — Callback receiver from channel service
- `channel-service/app/main.py` — Message delivery simulation
- `frontend/src/pages/GoalPage.jsx` — The main AI interaction UI
