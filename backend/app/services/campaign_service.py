# services/campaign_service.py
# Business logic for creating and launching campaigns
# Separated from routes to keep code clean and testable

import httpx
import asyncio
import random
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import uuid

from app.models.campaign import Campaign, CampaignStatus
from app.models.message import Message
from app.models.customer import Customer
from app.core.config import settings


class CampaignService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_and_launch(self, name: str, target_cluster: str, 
                                  channel: str, message_template: str,
                                  goal: str, ai_reasoning: str = "") -> str:
        """Creates campaign, generates individual messages, sends to channel service"""
        
        # 1. Create campaign record
        campaign = Campaign(
            id=str(uuid.uuid4()),
            name=name,
            goal=goal,
            target_cluster=target_cluster,
            channel=channel,
            message_template=message_template,
            ai_reasoning=ai_reasoning,
            status=CampaignStatus.running,
            launched_at=datetime.utcnow()
        )
        self.db.add(campaign)
        await self.db.flush()  # flush = write to DB without committing
        
        # 2. Get all customers in target cluster
        result = await self.db.execute(
            select(Customer).where(Customer.dna_cluster == target_cluster)
        )
        customers = result.scalars().all()
        
        if not customers:
            campaign.status = CampaignStatus.failed
            await self.db.commit()
            return campaign.id
        
        # 3. Create individual message records
        messages_to_send = []
        for customer in customers:
            # Personalize the message template
            personalized = message_template.replace("{name}", customer.name.split()[0])
            
            # Determine recipient based on channel
            if channel == "email":
                recipient = customer.email
            else:
                recipient = customer.phone or customer.email
            
            msg = Message(
                id=str(uuid.uuid4()),
                campaign_id=campaign.id,
                customer_id=customer.id,
                personalized_message=personalized,
                channel=channel,
                recipient=recipient,
                status="sent",
                sent_at=datetime.utcnow()
            )
            self.db.add(msg)
            messages_to_send.append({
                "message_id": msg.id,
                "recipient": recipient,
                "message": personalized,
                "channel": channel,
                "customer_name": customer.name
            })
        
        campaign.total_sent = len(messages_to_send)
        await self.db.commit()
        
        # 4. Send to channel service (fire and forget — don't await)
        # We don't wait for callbacks here. Channel service will call us back.
        asyncio.create_task(
            self._send_to_channel_service(campaign.id, messages_to_send)
        )
        
        return campaign.id

    async def _send_to_channel_service(self, campaign_id: str, messages: list):
        """Sends campaign messages to the channel service"""
        payload = {
            "campaign_id": campaign_id,
            "messages": messages,
            "callback_url": settings.CRM_CALLBACK_URL
        }
        
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{settings.CHANNEL_SERVICE_URL}/send",
                    json=payload
                )
                response.raise_for_status()
        except Exception as e:
            print(f"❌ Channel service error: {e}")
            # In production: add to retry queue (Celery + Redis)
            # For now: log and continue — callbacks may still come
