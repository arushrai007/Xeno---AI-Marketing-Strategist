# api/routes/seed.py
# Seeds the database with realistic fake data
# Run this once to populate the DB for demo

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
import random
from datetime import datetime, timedelta
import uuid

from app.core.database import get_db
from app.models.customer import Customer
from app.models.order import Order

router = APIRouter()

INDIAN_NAMES = [
    "Priya Sharma", "Rahul Gupta", "Anita Singh", "Vikram Patel", "Neha Verma",
    "Arjun Mehta", "Sunita Joshi", "Ravi Kumar", "Pooja Agarwal", "Amit Yadav",
    "Kavya Reddy", "Suresh Nair", "Deepika Pillai", "Rajesh Tiwari", "Meera Iyer",
    "Aditya Bose", "Shweta Chatterjee", "Nikhil Desai", "Anjali Malhotra", "Sanjay Pandey",
    "Divya Krishnan", "Kiran Shah", "Tanvi Jain", "Rohit Mishra", "Shreya Das"
]

PRODUCT_CATEGORIES = ["Skincare", "Makeup", "Haircare", "Fragrance", "Wellness"]
PRODUCTS = {
    "Skincare": ["Vitamin C Serum", "Moisturizer SPF50", "Night Cream", "Face Wash"],
    "Makeup": ["Foundation", "Lipstick Set", "Eye Palette", "Blush"],
    "Haircare": ["Argan Oil Shampoo", "Hair Mask", "Serum", "Conditioner"],
    "Fragrance": ["Rose Perfume", "Oud Collection", "Fresh Mist", "Premium Set"],
    "Wellness": ["Collagen Supplement", "Vitamin Bundle", "Glow Pills", "Face Roller"]
}


@router.post("/customers")
async def seed_customers(count: int = 200, db: AsyncSession = Depends(get_db)):
    """Seeds realistic Indian beauty brand customers"""
    
    existing = await db.scalar(select(func.count(Customer.id)))
    if existing > 0:
        return {"message": f"Already have {existing} customers. Clear DB first."}
    
    now = datetime.utcnow()
    customers_created = 0
    
    for i in range(count):
        name = random.choice(INDIAN_NAMES) + f" {i+1}"
        
        # Simulate different customer types naturally
        customer_type = random.choices(
            ["premium", "loyal", "at_risk", "discount", "new"],
            weights=[15, 25, 25, 20, 15]
        )[0]
        
        if customer_type == "premium":
            order_count = random.randint(5, 15)
            days_since_last = random.randint(5, 30)
            avg_order = random.uniform(2000, 8000)
        elif customer_type == "loyal":
            order_count = random.randint(3, 8)
            days_since_last = random.randint(20, 60)
            avg_order = random.uniform(800, 2500)
        elif customer_type == "at_risk":
            order_count = random.randint(2, 6)
            days_since_last = random.randint(90, 200)
            avg_order = random.uniform(600, 2000)
        elif customer_type == "discount":
            order_count = random.randint(3, 10)
            days_since_last = random.randint(15, 50)
            avg_order = random.uniform(200, 600)
        else:  # new
            order_count = random.randint(1, 2)
            days_since_last = random.randint(1, 25)
            avg_order = random.uniform(400, 1500)
        
        total_spend = avg_order * order_count
        last_order = now - timedelta(days=days_since_last)
        
        customer = Customer(
            id=str(uuid.uuid4()),
            name=name,
            email=f"user{i+1}@example.com",
            phone=f"+91{''.join([str(random.randint(0,9)) for _ in range(10)])}",
            total_spend=round(total_spend, 2),
            order_count=order_count,
            avg_order_value=round(avg_order, 2),
            last_order_date=last_order,
            preferred_channel=random.choice(["whatsapp", "whatsapp", "email", "sms"]),
            dna_cluster="Unclassified"
        )
        db.add(customer)
        customers_created += 1
        
        # Create order history
        for j in range(order_count):
            days_ago = days_since_last + (j * random.randint(15, 45))
            category = random.choice(PRODUCT_CATEGORIES)
            order = Order(
                id=str(uuid.uuid4()),
                customer_id=customer.id,
                amount=round(avg_order * random.uniform(0.7, 1.3), 2),
                product_category=category,
                product_name=random.choice(PRODUCTS[category]),
                created_at=now - timedelta(days=days_ago)
            )
            db.add(order)
    
    await db.commit()
    return {"message": f"✅ Created {customers_created} customers with order history", "count": customers_created}
