# models/campaign.py
from sqlalchemy import Column, String, Text, DateTime, JSON, Enum, Integer
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
import enum
from app.core.database import Base


class CampaignStatus(str, enum.Enum):
    draft = "draft"
    running = "running"
    completed = "completed"
    paused = "paused"
    failed = "failed"


class Campaign(Base):
    __tablename__ = "campaigns"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, nullable=False)
    
    # The original business goal the marketer entered
    goal = Column(Text, nullable=True)
    
    # Which DNA cluster this campaign targets
    target_cluster = Column(String, nullable=False)
    
    # Channel: whatsapp, sms, or email
    channel = Column(String, nullable=False)
    
    # The message template — {name} will be replaced per customer
    message_template = Column(Text, nullable=False)
    
    # AI reasoning — why did the AI choose this campaign?
    ai_reasoning = Column(Text, nullable=True)
    
    status = Column(String, default=CampaignStatus.draft)
    
    # Aggregate stats — updated as callbacks come in
    total_sent = Column(Integer, default=0)
    total_delivered = Column(Integer, default=0)
    total_failed = Column(Integer, default=0)
    total_opened = Column(Integer, default=0)
    total_clicked = Column(Integer, default=0)
    total_purchased = Column(Integer, default=0)
    
    created_at = Column(DateTime, server_default=func.now())
    launched_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)

    messages = relationship("Message", back_populates="campaign", lazy="selectin")

    def __repr__(self):
        return f"<Campaign '{self.name}' → {self.target_cluster}>"
