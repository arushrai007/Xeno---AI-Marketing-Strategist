# XENO AI Marketing Strategist — Complete Learning Guide
# Read this FIRST. Understand EVERYTHING. Explain ANYTHING.

---

## 1. WHAT YOU'RE BUILDING (say this in interview)

"An AI Marketing Strategist — not a CRM, not a chatbot.
A marketer enters a business goal like 'increase repeat purchases by 15%'.
The AI agent analyzes the customer database, clusters shoppers into DNA profiles,
recommends a campaign strategy, generates personalized messages, picks the right channel,
launches the campaign, tracks real-time delivery callbacks, and gives strategic recommendations.
It's an autonomous marketing brain, not a form-filling tool."

---

## 2. SYSTEM ARCHITECTURE (draw this on whiteboard)

```
┌─────────────────────────────────────────────────────────┐
│                    React Frontend                        │
│   Goal Input → Agent Steps UI → Dashboard → Insights    │
└────────────────────┬────────────────────────────────────┘
                     │ HTTP REST (JSON)
┌────────────────────▼────────────────────────────────────┐
│              FastAPI Backend (CRM Service)               │
│                                                          │
│  POST /api/agent/run     → AI Agent orchestrator        │
│  GET  /api/customers     → Customer data                 │
│  GET  /api/campaigns     → Campaign management          │
│  POST /api/receipts      → Callback receiver            │
│  GET  /api/analytics     → Performance insights         │
│                                                          │
│  ┌──────────────────┐   ┌───────────────────────┐      │
│  │   Claude Agent   │   │      PostgreSQL        │      │
│  │  (Tool Calling)  │   │  customers, orders,    │      │
│  │                  │   │  campaigns, messages,  │      │
│  └──────────────────┘   │  receipts, dna_clusters│      │
│                          └───────────────────────┘      │
└────────────────────┬────────────────────────────────────┘
                     │ HTTP (Send API)
┌────────────────────▼────────────────────────────────────┐
│           Channel Service (Separate Microservice)        │
│                                                          │
│  POST /send         → Receives campaign messages        │
│  Simulates: WhatsApp, SMS, Email delivery               │
│  Async callbacks → CRM POST /api/receipts               │
│  Statuses: queued→sent→delivered→opened→clicked         │
└─────────────────────────────────────────────────────────┘
```

WHY TWO SERVICES?
- Real world: WhatsApp/SMS providers are external services
- They don't deliver instantly — they callback when status changes
- This models the real async nature of message delivery
- Shows you understand distributed systems

---

## 3. DATABASE SCHEMA (explain every table)

### customers
- id, name, email, phone
- total_spend: lifetime value
- order_count: how many times they bought
- last_order_date: when they last bought
- preferred_channel: whatsapp/sms/email
- dna_cluster: which personality group they belong to
- created_at

WHY: This is the foundation. Every AI decision starts from this data.

### orders
- id, customer_id (foreign key), amount
- product_category: fashion/food/beauty etc.
- created_at

WHY: Order history is what lets the AI identify patterns.

### dna_clusters
- id, name (Premium Buyers, Loyal Customers, At-Risk, Discount Hunters)
- description: what defines this cluster
- criteria: JSON of the rules used to assign customers here
- customer_count

WHY: Shopper DNA is the AI's way of grouping customers by behavior,
not demographics. It's more actionable than "age 25-35".

### campaigns
- id, name, goal (the original marketer input)
- target_cluster: which DNA group
- channel: whatsapp/sms/email
- message_template: the AI-generated message
- status: draft/running/completed/paused
- created_at, launched_at

### messages (one per customer per campaign)
- id, campaign_id, customer_id
- personalized_message: customized for this specific customer
- channel, recipient (phone/email)
- status: queued/sent/delivered/failed/opened/clicked/purchased
- sent_at, delivered_at, opened_at, clicked_at

WHY: We track each message individually so we know EXACTLY
how each customer interacted with each campaign.

### agent_runs
- id, goal (marketer's input)
- steps: JSON array of what the AI did step by step
- status: running/completed/failed
- created_at

WHY: We persist the agent's reasoning so the marketer can
review what the AI decided and why.

---

## 4. THE AI AGENT — MOST IMPORTANT PART

### What is "Tool Calling"?
Normal Claude: You ask a question, Claude responds with text.
Tool Calling: You give Claude a list of "tools" (functions).
Claude decides WHICH tool to call and WITH WHAT arguments.
Your code executes the tool. Claude gets the result. Claude decides next step.

### How our agent works:

```python
# You give Claude these tools:
tools = [
    analyze_customers,      # query DB, return stats
    create_dna_clusters,    # segment customers by behavior  
    recommend_campaign,     # pick campaign type for the goal
    generate_message,       # write personalized message
    select_channel,         # pick best channel per cluster
    launch_campaign,        # actually send via channel service
    get_campaign_stats,     # fetch callback results
    recommend_next_action   # final strategic advice
]

# Claude receives the goal and decides what to do:
# "Increase repeat purchases by 15%"
# → Claude calls analyze_customers({})
# → Gets back: {"total": 1000, "avg_spend": 2500, "lapsed": 340}
# → Claude calls create_dna_clusters({})  
# → Gets back: [{"name": "At-Risk", "count": 234}, ...]
# → Claude calls recommend_campaign({"cluster": "At-Risk"})
# → ... and so on until the campaign is launched
```

### The agentic loop:
```
goal → Claude thinks → calls tool → tool runs → 
result back to Claude → Claude thinks → calls next tool → 
... until Claude says "I'm done"
```

This is what "agentic AI" means — the AI decides its own next steps.

---

## 5. THE CHANNEL SERVICE CALLBACK LOOP

### Why it's async (explain this clearly):
When you send 1000 WhatsApp messages, you don't get 1000 instant replies.
Messages take time to deliver. Users open them later. Some never open.
So the channel service:
1. Receives the send request
2. Immediately returns {"status": "queued", "message_id": "xyz"}
3. Later (1-30 seconds in our simulation), fires callbacks for each message

### The callback flow:
```
CRM sends: POST channel-service/send {messages: [...]}
Channel returns: {accepted: 1000}

# Then asynchronously, for each message:
Channel calls: POST crm/api/receipts {message_id, status: "delivered"}
Channel calls: POST crm/api/receipts {message_id, status: "opened"}   # 60% chance
Channel calls: POST crm/api/receipts {message_id, status: "clicked"}  # 30% chance
```

### Simulation weights (be ready to explain these):
- 90% delivered (10% fail — network issues, wrong number)
- 55% opened (of delivered) — realistic for WhatsApp
- 25% clicked (of opened) — realistic CTR
- 8% purchased (of clicked) — realistic conversion

---

## 6. FASTAPI — WHY WE CHOSE IT

FastAPI is a Python web framework. Why it's good here:
- async/await native — perfect for AI calls that take time
- Auto-generates API docs at /docs (great for demo)
- Pydantic models — automatic request validation
- Fast to write — matters in 4 days

Key concepts you need to know:

```python
@app.post("/api/agent/run")        # decorator = "when POST /api/agent/run is called"
async def run_agent(request: GoalRequest):  # async = non-blocking
    result = await agent.run(request.goal)  # await = wait for AI response
    return result                           # FastAPI auto-converts to JSON
```

---

## 7. REACT FRONTEND — KEY CONCEPTS

### Component hierarchy:
```
App
├── Layout (sidebar + topbar)
├── GoalPage (marketer enters their goal)
├── AgentPage (watch AI work step by step)
│   ├── AgentStepCard (each step visualized)
│   └── AgentThinking (loading state)
├── DashboardPage (campaign performance)
│   ├── DNAChart (cluster breakdown)
│   ├── CampaignStats (sent/delivered/opened)
│   └── LiveFeed (real-time callbacks)
└── InsightsPage (AI recommendations)
```

### State management:
- Local state (useState) for UI state
- React Query for server data fetching + caching
- No Redux needed — this app isn't complex enough

### Real-time updates:
We poll /api/campaigns/{id}/stats every 3 seconds while campaign is running.
Why polling not WebSockets? Simpler, works everywhere, good enough for this demo.

---

## 8. KEY INTERVIEW QUESTIONS & YOUR ANSWERS

Q: "Why Python not Java?"
A: "FastAPI's native async support is perfect for LLM calls that can take 10-30 seconds.
   The anthropic SDK in Python is cleaner for agentic workflows. Given the 4-day scope,
   Python let me move faster without sacrificing system design quality."

Q: "How does your agent decide what to do next?"
A: "Claude decides. I give it tools and a goal. Claude's reasoning model picks which tool
   to call and with what arguments. I just execute the tools and return results.
   The intelligence is in the model, my job was designing the right tools."

Q: "What happens if the channel service is down?"
A: "The CRM marks messages as 'queued_failed'. In production I'd add a retry queue
   with exponential backoff using Celery + Redis. For this scope I log the failure
   and surface it in the dashboard."

Q: "How would this scale to 1 million customers?"
A: "Three changes: 1) DNA clustering moves to a background job (APScheduler/Celery),
   not real-time. 2) Campaign sends become async tasks, not synchronous loops.
   3) PostgreSQL gets read replicas for analytics queries. The architecture
   supports this — I'd just add workers."

Q: "Walk me through a callback coming in."
A: "Channel service POSTs to /api/receipts with message_id and status.
   CRM finds the message record, updates its status and timestamp.
   Campaign stats are aggregated counts from message statuses.
   Frontend polls stats every 3 seconds and updates the charts."

---

## 9. TRADEOFFS YOU MADE (say these proactively)

1. "No authentication — in production I'd use JWT tokens, but for demo scope
   it adds complexity without demonstrating the core ideas."

2. "DNA clustering is rule-based, not ML clustering (k-means etc).
   I chose this because it's explainable — you can tell the marketer
   exactly WHY a customer is in a cluster. ML clustering would be a 
   black box. For a marketing tool, explainability matters."

3. "Polling instead of WebSockets for live updates — simpler, no connection
   management, works fine at demo scale. At scale I'd use WebSockets or SSE."

4. "SQLite for local dev, PostgreSQL for production. Same SQLAlchemy code,
   just different connection string."

---

## 10. YOUR DEMO SCRIPT (practice this)

1. "Here's a brand — PureGlow Beauty. 1000 customers, 3 years of order data."
2. "The marketing manager has one goal:" [type: "increase repeat purchases by 15%"]
3. "Watch the AI work..." [show step-by-step agent execution]
4. "Step 1: AI analyzes the database — 1000 customers, 340 haven't bought in 90 days"
5. "Step 2: AI creates Shopper DNA — 4 clusters appear"
6. "Step 3: AI recommends Win-Back campaign for At-Risk cluster"
7. "Step 4: AI writes personalized messages — different for each customer"
8. "Step 5: AI picks WhatsApp — highest open rate for this cluster"
9. "Step 6: Campaign launches — 287 messages sent"
10. "Watch the callbacks..." [dashboard updates in real-time]
11. "Step 7: 94% delivered, 52% opened, 23% clicked"
12. "Step 8: AI says — 'At-Risk segment responded well. Recommend sending
    premium offer to Loyal Customers next. Projected 12% revenue lift.'"
13. "The marketer didn't segment. Didn't write copy. Didn't analyze results.
    The AI did all of it."
