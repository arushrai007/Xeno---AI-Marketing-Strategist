# backend/app/main.py
# ENTRY POINT of the entire backend.
# FastAPI creates the web server. We register all routes here.
# Run with: uvicorn app.main:app --reload

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.core.database import engine, Base
from app.api.routes import customers, campaigns, agent, receipts, analytics, seed
from app.core.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    # STARTUP: create all DB tables automatically
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("✅ Database tables created")
    yield
    print("🛑 Server shutting down")


app = FastAPI(
    title="Xeno AI Marketing Strategist",
    description="AI-native CRM that turns business goals into campaigns",
    version="1.0.0",
    lifespan=lifespan
)

# CORS allows React (port 5173) to call our API (port 8000)
# Browsers block cross-origin requests by default — this unlocks it
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(customers.router, prefix="/api/customers", tags=["customers"])
app.include_router(campaigns.router, prefix="/api/campaigns", tags=["campaigns"])
app.include_router(agent.router, prefix="/api/agent", tags=["agent"])
app.include_router(receipts.router, prefix="/api/receipts", tags=["receipts"])
app.include_router(analytics.router, prefix="/api/analytics", tags=["analytics"])
app.include_router(seed.router, prefix="/api/seed", tags=["seed"])


@app.get("/")
async def root():
    return {"status": "running", "product": "Xeno AI Marketing Strategist"}


@app.get("/health")
async def health():
    return {"status": "healthy"}
