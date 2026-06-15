from sqlalchemy import Column, String, Integer, Text, JSON, DateTime, Float
from sqlalchemy.sql import func
import uuid
from app.core.database import Base


class DNACluster(Base):
    __tablename__ = "dna_clusters"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    color = Column(String, default="#6366f1")
    icon = Column(String, default="users")
    criteria = Column(JSON, nullable=True)
    customer_count = Column(Integer, default=0)
    avg_spend = Column(Float, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
