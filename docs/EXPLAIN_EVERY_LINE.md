# EXPLAIN EVERY LINE — Interview Prep Guide
# If an interviewer points at ANY line and asks "explain this" — here's your answer.

---

## FROM: backend/app/agents/marketing_agent.py

### Line: `client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)`
"This creates the Anthropic client. It reads the API key from our config,
which reads it from the .env file. We create this once at module level,
not inside functions, so we don't recreate it on every request."

### Line: `"type": "object", "properties": {}, "required": []`
"This is JSON Schema — a standard for describing data structures.
Claude reads this to know what parameters to pass to the tool.
Empty properties means no arguments needed — just call it."

### Line: `while True:`
"This is the agentic loop. It keeps running until Claude says stop_reason == 'end_turn'.
Claude drives the loop — I don't hardcode how many steps to take."

### Line: `if response.stop_reason == "end_turn":`
"Claude signals it's done by returning stop_reason='end_turn'.
This means Claude has no more tool calls to make — it's satisfied with what it did."

### Line: `if response.stop_reason == "tool_use":`
"This means Claude wants to call one of our tools.
The response.content will contain tool_use blocks with the tool name and arguments."

### Line: `messages.append({"role": "assistant", "content": response.content})`
"We add Claude's response to the message history.
Claude has NO memory between API calls — we must send the full conversation history
every time. This is how we maintain context across the agentic loop."

### Line: `tool_results.append({"type": "tool_result", "tool_use_id": block.id, ...})`
"After running a tool, we package the result with the tool_use_id.
Claude needs the ID to match the result with the tool call it made.
This is how Claude knows 'I called analyze_customers and got back {total: 200}'.'"

### Line: `asyncio.create_task(self._send_to_channel_service(...))`
"create_task is fire-and-forget async. We don't await it.
This means: start sending messages in the background, return immediately.
The campaign is 'launched' the moment we start sending, not when all messages arrive.
Real-world: you don't wait for 10,000 messages to queue before showing success."

---

## FROM: channel-service/app/main.py

### Line: `async def simulate_message_lifecycle(message, callback_url):`
"This function runs independently for each message.
Because it's async, thousands can run concurrently without blocking each other.
Python's event loop schedules them efficiently."

### Line: `await asyncio.sleep(random.uniform(0.5, 2.0))`
"Simulates network latency. Real messages don't arrive instantly.
random.uniform gives a float between 0.5 and 2.0 seconds.
This makes the demo feel real — you watch callbacks trickle in."

### Line: `if random.random() < channel_config["deliver_rate"]:`
"random.random() gives a float 0.0 to 1.0.
If deliver_rate is 0.92, this condition is true 92% of the time.
Simple but accurate probability simulation."

### Line: `await fire_callback(callback_url, message.message_id, "opened")`
"We POST to the CRM's /api/receipts/callback endpoint.
This is exactly how real WhatsApp Business API works:
they POST a webhook to your URL when message status changes."

---

## FROM: backend/app/api/routes/receipts.py

### Line: `status_order = ["queued", "sent", "delivered", "opened", "clicked", "purchased", "failed"]`
"This enforces the status lifecycle. Messages can only move forward.
A message can't go from 'clicked' back to 'delivered'.
This prevents out-of-order callbacks from corrupting the data."

### Line: `campaign.total_delivered = (campaign.total_delivered or 0) + 1`
"Incremental counter update. Instead of COUNT(*) querying all messages
every time a callback arrives, we just increment the counter.
This is O(1) instead of O(n) — critical at scale."

### Line: `await db.commit()`
"Commits the transaction. SQLAlchemy uses transactions by default.
Until commit(), changes are in-memory only.
If the server crashes before commit, the data is NOT saved — that's safe."

---

## FROM: backend/app/core/database.py

### Line: `engine = create_async_engine(settings.DATABASE_URL, echo=settings.DEBUG)`
"The engine manages the connection pool — a set of reusable DB connections.
async means: when waiting for DB, Python handles other requests (non-blocking).
echo=True prints every SQL query — useful for debugging, off in production."

### Line: `async def get_db():`
"This is a FastAPI dependency. FastAPI calls this for every request that needs DB.
yield = give the session to the route handler.
The try/except/finally = if route succeeds, commit; if error, rollback.
This is the unit-of-work pattern."

---

## FROM: backend/app/models/customer.py

### Line: `id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))`
"UUID instead of auto-increment integer for two reasons:
1. Safe to expose in API URLs (sequential IDs let attackers enumerate records)
2. Can be generated client-side, before the DB inserts it
lambda: means: call uuid4() each time a new record is created, not once at class definition."

### Line: `orders = relationship("Order", back_populates="customer", lazy="selectin")`
"SQLAlchemy relationship — when you load a customer, automatically load their orders.
selectin = uses a second SELECT query, not a JOIN.
Better for collections — avoids the N+1 query problem for lists."

---

## SYSTEM DESIGN QUESTIONS

Q: "Why SQLite instead of PostgreSQL?"
A: "SQLite for local development — zero setup, file-based, perfect for prototyping.
Same SQLAlchemy ORM code works for both. Switching to PostgreSQL is one config change.
In production I'd use PostgreSQL with asyncpg driver for concurrent connections."

Q: "How would you handle 10 million customers?"
A: "Three changes:
1. DNA clustering moves to a nightly background job (Celery beat) not real-time
2. Campaign sends go through a task queue (Celery + Redis) with workers
3. Analytics queries use read replicas or a separate analytics DB (ClickHouse)"

Q: "What if the channel service goes down during a campaign?"
A: "Current behavior: messages get sent but callbacks never arrive, stats stay at 0.
Production fix: retry queue with exponential backoff.
Architecture: Celery task for each callback, retries 3x with 5s/30s/5min delays.
After max retries: mark as 'callback_failed' and alert."

Q: "Why SSE instead of WebSockets for agent updates?"
A: "SSE = Server-Sent Events. One-way: server → client.
WebSockets = two-way.
For agent updates we only need server→client, so SSE is simpler.
SSE works over HTTP/1.1, auto-reconnects, no library needed.
Would use WebSockets if we needed bidirectional (e.g. marketer could interrupt the agent)."

Q: "Is your DNA clustering ML or rule-based?"
A: "Rule-based — deliberately. Reasons:
1. Explainability: marketer can understand WHY a customer is 'At-Risk'
2. No training data needed — works on day 1
3. No model drift — rules don't change unless you change them
At scale: I'd combine both. Rules for initial classification,
ML (k-means or HDBSCAN) for discovering new behavioral patterns."
