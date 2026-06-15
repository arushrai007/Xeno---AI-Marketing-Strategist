# models/agent_run.py
# Stores each AI agent execution
# This lets us show the marketer what the AI did step by step

from sqlalchemy import Column, String, Text, DateTime, JSON
from sqlalchemy.sql import func
import uuid
from app.core.database import Base


class AgentRun(Base):
    __tablename__ = "agent_runs"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    
    goal = Column(Text, nullable=False)  # what the marketer asked for
    
    # steps = list of {step_number, tool_name, input, output, timestamp}
    # JSON field stores arbitrary nested data
    steps = Column(JSON, default=list)
    
    status = Column(String, default="running")  # running/completed/failed
    
    # Final AI recommendation text
    recommendation = Column(Text, nullable=True)
    
    # Which campaign was created from this run
    campaign_id = Column(String, nullable=True)
    
    created_at = Column(DateTime, server_default=func.now())
    completed_at = Column(DateTime, nullable=True)
