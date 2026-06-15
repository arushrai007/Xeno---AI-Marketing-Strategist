# api/routes/campaigns.py
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.models.campaign import Campaign
from app.models.message import Message

router = APIRouter()


@router.get("")
async def get_campaigns(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Campaign).order_by(Campaign.created_at.desc()))
    campaigns = result.scalars().all()
    return campaigns


@router.get("/{campaign_id}")
async def get_campaign(campaign_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Campaign).where(Campaign.id == campaign_id))
    return result.scalar_one_or_none()


@router.get("/{campaign_id}/stats")
async def get_campaign_stats(campaign_id: str, db: AsyncSession = Depends(get_db)):
    """Real-time campaign stats — frontend polls this every 3 seconds"""
    result = await db.execute(select(Campaign).where(Campaign.id == campaign_id))
    campaign = result.scalar_one_or_none()
    if not campaign:
        return {"error": "Not found"}
    
    sent = campaign.total_sent or 0
    delivered = campaign.total_delivered or 0
    opened = campaign.total_opened or 0
    clicked = campaign.total_clicked or 0
    
    return {
        "id": campaign.id,
        "name": campaign.name,
        "status": campaign.status,
        "total_sent": sent,
        "total_delivered": delivered,
        "total_failed": campaign.total_failed or 0,
        "total_opened": opened,
        "total_clicked": clicked,
        "total_purchased": campaign.total_purchased or 0,
        "delivery_rate": round(delivered/sent*100, 1) if sent > 0 else 0,
        "open_rate": round(opened/delivered*100, 1) if delivered > 0 else 0,
        "ctr": round(clicked/opened*100, 1) if opened > 0 else 0,
        "conversion_rate": round((campaign.total_purchased or 0)/clicked*100, 1) if clicked > 0 else 0
    }
