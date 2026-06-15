# api/routes/agent.py
# The /api/agent endpoints
# Uses Server-Sent Events (SSE) to stream agent steps to frontend in real-time

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
import json
import uuid
from datetime import datetime

from app.core.database import get_db
from app.agents.marketing_agent import MarketingAgent
from app.models.agent_run import AgentRun
from sqlalchemy import select

router = APIRouter()


class GoalRequest(BaseModel):
    goal: str
    brand_name: str = "PureGlow Beauty"


@router.post("/run")
async def run_agent(request: GoalRequest, db: AsyncSession = Depends(get_db)):
    """
    Starts the AI agent with a business goal.
    Returns a Server-Sent Events stream — frontend receives updates in real-time.
    
    SSE format: data: {json}\n\n
    """
    
    # Create agent run record
    run = AgentRun(
        id=str(uuid.uuid4()),
        goal=request.goal,
        status="running",
        steps=[]
    )
    db.add(run)
    await db.commit()
    
    agent = MarketingAgent(db)
    
    async def event_stream():
        """Generator that yields SSE events"""
        try:
            # Send initial event
            yield f"data: {json.dumps({'type': 'start', 'run_id': run.id, 'goal': request.goal})}\n\n"
            
            # Run the agent — each step is yielded as an event
            async for step_update in agent.run(request.goal, run.id):
                yield f"data: {json.dumps(step_update)}\n\n"
            
            # Mark run as complete
            run.status = "completed"
            run.completed_at = datetime.utcnow()
            await db.commit()
            
        except Exception as e:
            run.status = "failed"
            await db.commit()
            yield f"data: {json.dumps({'type': 'error', 'message': str(e)})}\n\n"
    
    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no"  # Disable nginx buffering
        }
    )


@router.get("/runs")
async def get_runs(db: AsyncSession = Depends(get_db)):
    """Get all agent runs"""
    result = await db.execute(select(AgentRun).order_by(AgentRun.created_at.desc()))
    runs = result.scalars().all()
    return [{"id": r.id, "goal": r.goal, "status": r.status, 
             "steps": len(r.steps or []), "created_at": str(r.created_at)} for r in runs]


@router.get("/runs/{run_id}")
async def get_run(run_id: str, db: AsyncSession = Depends(get_db)):
    """Get a specific agent run with all steps"""
    result = await db.execute(select(AgentRun).where(AgentRun.id == run_id))
    run = result.scalar_one_or_none()
    if not run:
        return {"error": "Run not found"}
    return run
