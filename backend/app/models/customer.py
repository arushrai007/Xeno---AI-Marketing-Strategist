# models/customer.py
# Defines the Customer database table as a Python class
# SQLAlchemy reads this and creates the SQL table

from sqlalchemy import Column, String, Float, Integer, DateTime, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
import enum
from app.core.database import Base


class ChannelEnum(str, enum.Enum):
    whatsapp = "whatsapp"
    sms = "sms"
    email = "email"


class DNAClusterEnum(str, enum.Enum):
    premium_buyers = "Premium Buyers"
    loyal_customers = "Loyal Customers"
    at_risk = "At-Risk Customers"
    discount_hunters = "Discount Hunters"
    new_customers = "New Customers"
    unclassified = "Unclassified"


class Customer(Base):
    __tablename__ = "customers"  # actual SQL table name

    # Primary key — unique ID for each customer
    # We use UUID (random string) instead of auto-increment integer
    # because UUIDs are safe to expose in APIs (can't guess other IDs)
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    phone = Column(String, nullable=True)
    
    # Business metrics — used by AI for DNA clustering
    total_spend = Column(Float, default=0.0)      # lifetime value in ₹
    order_count = Column(Integer, default=0)       # total orders placed
    avg_order_value = Column(Float, default=0.0)   # total_spend / order_count
    
    # last_order_date = when did they last buy?
    # NULL means never bought (lead, not customer)
    last_order_date = Column(DateTime, nullable=True)
    
    # preferred_channel = what channel gets best engagement for this person
    preferred_channel = Column(String, default="whatsapp")
    
    # dna_cluster = which shopper personality group
    # Set by AI agent after analysis
    dna_cluster = Column(String, default="Unclassified")
    
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationships = how this table connects to others
    # "lazy='selectin'" = automatically load related orders when you load a customer
    orders = relationship("Order", back_populates="customer", lazy="selectin")
    messages = relationship("Message", back_populates="customer", lazy="selectin")

    def __repr__(self):
        return f"<Customer {self.name} ({self.dna_cluster})>"
