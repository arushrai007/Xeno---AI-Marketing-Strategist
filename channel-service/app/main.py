# channel-service/app/main.py
# SEPARATE MICROSERVICE — runs on port 8001
# 
# This simulates real messaging providers (WhatsApp, SMS, Email)
# It does NOT actually send messages — it simulates delivery
#
# WHY ASYNC CALLBACKS?
# Real messaging providers work like this:
# 1. You POST a message to their API
# 2. They return immediately: {"accepted": true}
# 3. Later (seconds to hours), they POST back: {"status": "delivered"}
# 4. Even later: {"status": "opened"}, {"status": "clicked"}
# This is called a "webhook callback" pattern
# Our simulation replicates this exactly

from urllib import request

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import asyncio
import httpx
import random
from datetime import datetime
from pydantic import BaseModel
from typing import List
import uuid

app = FastAPI(title="Xeno Channel Service (Stub)", version="1.0.0")

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


class MessagePayload(BaseModel):
    message_id: str
    recipient: str
    message: str
    channel: str
    customer_name: str = ""


class SendRequest(BaseModel):
    campaign_id: str
    messages: List[MessagePayload]
    callback_url: str  # where to POST status updates


# Delivery simulation weights — realistic industry benchmarks
DELIVERY_WEIGHTS = {
    "whatsapp": {
        "deliver_rate": 0.92,    # 92% delivery (WhatsApp is very reliable)
        "open_rate": 0.65,       # 65% open rate (much higher than email)
        "click_rate": 0.30,      # 30% of opens click
        "purchase_rate": 0.08,   # 8% of clicks convert
        "delays": {              # seconds between events
            "deliver": (1, 4),
            "open": (3, 15),
            "click": (5, 30),
            "purchase": (10, 60)
        }
    },
    "sms": {
        "deliver_rate": 0.88,
        "open_rate": 0.45,
        "click_rate": 0.15,
        "purchase_rate": 0.04,
        "delays": {"deliver": (1, 3), "open": (2, 10), "click": (5, 20), "purchase": (10, 40)}
    },
    "email": {
        "deliver_rate": 0.95,
        "open_rate": 0.22,       # Email open rates are much lower
        "click_rate": 0.15,
        "purchase_rate": 0.05,
        "delays": {"deliver": (1, 5), "open": (10, 60), "click": (20, 120), "purchase": (30, 180)}
    }
}


@app.post("/send")
async def send_messages(request: SendRequest):
    """
    Receives campaign messages from CRM.
    Schedules async callbacks to simulate delivery.
    Returns immediately — callbacks happen in background.
    """
    print(f"📨 Received {len(request.messages)} messages for campaign {request.campaign_id}")

    print("\n========== SEND DEBUG ==========")
    print("CALLBACK URL:")
    print(repr(request.callback_url))
    print("================================\n")
    
    # Schedule callbacks in background — don't block the response
    for message in request.messages:
        asyncio.create_task(
            simulate_message_lifecycle(message, request.callback_url)
        )
    
    return {
        "accepted": len(request.messages),
        "campaign_id": request.campaign_id,
        "status": "processing"
    }
    


async def simulate_message_lifecycle(message: MessagePayload, callback_url: str):
    """
    Simulates the full lifecycle of a single message.
    Fires callbacks with delays to mimic real-world delivery.
    """
    channel_config = DELIVERY_WEIGHTS.get(message.channel, DELIVERY_WEIGHTS["whatsapp"])
    
    # Random delay before first delivery attempt
    await asyncio.sleep(random.uniform(0.5, 2.0))
    
    # Step 1: Deliver or Fail
    if random.random() < channel_config["deliver_rate"]:
        # Message delivered
        delay = random.uniform(*channel_config["delays"]["deliver"])
        await asyncio.sleep(delay)
        await fire_callback(callback_url, message.message_id, "delivered")
        
        # Step 2: Maybe opened
        if random.random() < channel_config["open_rate"]:
            delay = random.uniform(*channel_config["delays"]["open"])
            await asyncio.sleep(delay)
            await fire_callback(callback_url, message.message_id, "opened")
            
            # Step 3: Maybe clicked
            if random.random() < channel_config["click_rate"]:
                delay = random.uniform(*channel_config["delays"]["click"])
                await asyncio.sleep(delay)
                await fire_callback(callback_url, message.message_id, "clicked")
                
                # Step 4: Maybe purchased
                if random.random() < channel_config["purchase_rate"]:
                    delay = random.uniform(*channel_config["delays"]["purchase"])
                    await asyncio.sleep(delay)
                    await fire_callback(callback_url, message.message_id, "purchased")
    else:
        # Message failed
        await asyncio.sleep(random.uniform(1, 3))
        failure_reasons = ["invalid_number", "user_blocked", "network_error", "rate_limited"]
        await fire_callback(callback_url, message.message_id, "failed", 
                           random.choice(failure_reasons))


async def fire_callback(callback_url: str, message_id: str, status: str, failure_reason: str = None):

    print("\n========== CALLBACK DEBUG ==========")
    print("URL:", repr(callback_url))
    print("STATUS:", status)
    print("MESSAGE:", message_id)
    print("====================================\n") 

    """POSTs a status callback to the CRM"""
    payload = {
        "message_id": message_id,
        "status": status,
        "timestamp": datetime.utcnow().isoformat()
    }
    if failure_reason:
        payload["failure_reason"] = failure_reason
    
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            await client.post(callback_url, json=payload)
            print(f"✅ Callback: {message_id[:8]}... → {status}")
    except Exception as e:
        print(f"❌ Callback failed: {e}")


@app.get("/health")
async def health():
    return {"status": "healthy", "service": "channel-service"}
