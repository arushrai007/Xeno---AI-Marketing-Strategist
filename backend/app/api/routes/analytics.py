# api/routes/analytics.py
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.core.database import get_db
from app.models.campaign import Campaign
from app.models.customer import Customer

router = APIRouter()


@router.get("/overview")
async def get_overview(db: AsyncSession = Depends(get_db)):
    total_campaigns = await db.scalar(select(func.count(Campaign.id)))
    total_customers = await db.scalar(select(func.count(Customer.id)))
    
    result = await db.execute(select(Campaign).order_by(Campaign.created_at.desc()).limit(10))
    campaigns = result.scalars().all()
    
    total_sent = sum(c.total_sent or 0 for c in campaigns)
    total_clicked = sum(c.total_clicked or 0 for c in campaigns)
    
    return {
        "total_campaigns": total_campaigns,
        "total_customers": total_customers,
        "total_messages_sent": total_sent,
        "overall_ctr": round(total_clicked/total_sent*100, 1) if total_sent > 0 else 0,
    }
