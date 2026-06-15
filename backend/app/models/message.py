# models/message.py
# One record per message sent to one customer in one campaign
# This is where callback statuses get updated

from sqlalchemy import Column, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from app.core.database import Base


class Message(Base):
    __tablename__ = "messages"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    
    campaign_id = Column(String, ForeignKey("campaigns.id", ondelete="CASCADE"), nullable=False)
    customer_id = Column(String, ForeignKey("customers.id", ondelete="CASCADE"), nullable=False)
    
    # The final personalized message (name substituted, tone adjusted)
    personalized_message = Column(Text, nullable=False)
    
    channel = Column(String, nullable=False)
    recipient = Column(String, nullable=False)  # phone number or email
    
    # Status lifecycle: queued → sent → delivered → opened → clicked → purchased
    # Or: queued → sent → failed
    status = Column(String, default="queued")
    
    # Timestamps for each status transition
    sent_at = Column(DateTime, nullable=True)
    delivered_at = Column(DateTime, nullable=True)
    opened_at = Column(DateTime, nullable=True)
    clicked_at = Column(DateTime, nullable=True)
    purchased_at = Column(DateTime, nullable=True)
    failed_at = Column(DateTime, nullable=True)
    failure_reason = Column(String, nullable=True)
    
    created_at = Column(DateTime, server_default=func.now())

    campaign = relationship("Campaign", back_populates="messages")
    customer = relationship("Customer", back_populates="messages")
