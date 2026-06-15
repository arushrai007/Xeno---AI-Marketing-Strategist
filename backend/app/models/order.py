# models/order.py
from sqlalchemy import Column, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from app.core.database import Base


class Order(Base):
    __tablename__ = "orders"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    
    # ForeignKey = this order BELONGS TO a customer
    # "customers.id" = references the id column in customers table
    # ondelete="CASCADE" = if customer deleted, delete their orders too
    customer_id = Column(String, ForeignKey("customers.id", ondelete="CASCADE"), nullable=False)
    
    amount = Column(Float, nullable=False)          # order value in ₹
    product_category = Column(String, nullable=True) # fashion, beauty, food etc.
    product_name = Column(String, nullable=True)
    
    created_at = Column(DateTime, server_default=func.now())

    # Back-reference to customer
    customer = relationship("Customer", back_populates="orders")

    def __repr__(self):
        return f"<Order ₹{self.amount} by customer {self.customer_id}>"
