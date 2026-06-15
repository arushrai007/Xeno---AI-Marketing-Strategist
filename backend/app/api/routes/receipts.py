# api/routes/receipts.py
# This is where the channel service POSTs callback updates
# When a message is delivered/opened/clicked, channel service calls this endpoint
# We update the message status and campaign aggregate stats

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from datetime import datetime
from typing import List

from app.core.database import get_db
from app.models.message import Message
from app.models.campaign import Campaign

router = APIRouter()


class ReceiptCallback(BaseModel):
    message_id: str
    status: str  # delivered, failed, opened, clicked, purchased
    timestamp: str = None
    failure_reason: str = None


class BatchReceiptCallback(BaseModel):
    receipts: List[ReceiptCallback]


@router.post("/callback")
async def receive_callback(payload: ReceiptCallback, db: AsyncSession = Depends(get_db)):
    """
    Called by channel service when message status changes.
    Updates message record and campaign aggregate counts.
    
    This is the KEY endpoint for the callback loop.
    """
    # Find the message
    result = await db.execute(select(Message).where(Message.id == payload.message_id))
    message = result.scalar_one_or_none()
    
    if not message:
        return {"error": "Message not found", "message_id": payload.message_id}
    
    now = datetime.utcnow()
    old_status = message.status
    
    # Update message status and timestamp
    # We only move FORWARD in the status lifecycle
    # (can't go from 'clicked' back to 'delivered')
    status_order = ["queued", "sent", "delivered", "opened", "clicked", "purchased", "failed"]
    
    if payload.status == "delivered" and old_status in ["queued", "sent"]:
        message.status = "delivered"
        message.delivered_at = now
    elif payload.status == "opened" and message.delivered_at:
        message.status = "opened"
        message.opened_at = now
    elif payload.status == "clicked" and message.opened_at:
        message.status = "clicked"
        message.clicked_at = now
    elif payload.status == "purchased" and message.clicked_at:
        message.status = "purchased"
        message.purchased_at = now
    elif payload.status == "failed":
        message.status = "failed"
        message.failed_at = now
        message.failure_reason = payload.failure_reason
    
    # Update campaign aggregate stats
    # Instead of counting from scratch each time (expensive),
    # we increment/decrement the counters
    campaign_result = await db.execute(select(Campaign).where(Campaign.id == message.campaign_id))
    campaign = campaign_result.scalar_one_or_none()
    
    if campaign:
        if payload.status == "delivered":
            campaign.total_delivered = (campaign.total_delivered or 0) + 1
        elif payload.status == "failed":
            campaign.total_failed = (campaign.total_failed or 0) + 1
        elif payload.status == "opened":
            campaign.total_opened = (campaign.total_opened or 0) + 1
        elif payload.status == "clicked":
            campaign.total_clicked = (campaign.total_clicked or 0) + 1
        elif payload.status == "purchased":
            campaign.total_purchased = (campaign.total_purchased or 0) + 1
    
    await db.commit()
    
    return {"status": "updated", "message_id": payload.message_id, "new_status": payload.status}


@router.post("/callback/batch")
async def receive_batch_callback(payload: BatchReceiptCallback, db: AsyncSession = Depends(get_db)):
    """Batch version for efficiency — channel service can send multiple callbacks at once"""
    results = []
    for receipt in payload.receipts:
        result = await receive_callback(receipt, db)
        results.append(result)
    return {"processed": len(results), "results": results}
