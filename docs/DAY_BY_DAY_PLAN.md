# 4-Day Execution Plan — Xeno AI Marketing Strategist

## Day 1 — Foundation (Backend + Data)
GOAL: Backend running, DB seeded, API working

### Morning (3 hours)
1. Clone/init the project structure
2. `cp .env.example .env` — add your ANTHROPIC_API_KEY
3. `pip install -r requirements.txt`
4. `uvicorn app.main:app --reload` — server should start
5. Visit http://localhost:8000/docs — FastAPI auto-generates this!
   (This is GREAT to show in your demo — "here's the full API documentation")

### Afternoon (3 hours)
6. POST http://localhost:8000/api/seed/customers?count=200
   - Check it returns {"message": "✅ Created 200 customers..."}
7. GET http://localhost:8000/api/customers/stats
   - Should show cluster counts (all Unclassified for now)
8. GET http://localhost:8000/api/customers?limit=10
   - Should show customer records

### Evening (2 hours)  
9. Start channel service: `uvicorn app.main:app --port 8001`
10. Test callback loop manually:
    POST http://localhost:8001/send with a test payload
    Watch it callback to http://localhost:8000/api/receipts/callback

END OF DAY 1 CHECKPOINT:
✅ Backend runs on :8000
✅ Channel service runs on :8001  
✅ 200 customers seeded in DB
✅ Callback loop tested manually

---

## Day 2 — AI Agent
GOAL: Full agent run working end-to-end

### Morning (3 hours)
1. Add real ANTHROPIC_API_KEY to .env
2. Test the agent manually with curl:
   curl -X POST http://localhost:8000/api/agent/run \
     -H "Content-Type: application/json" \
     -d '{"goal": "increase repeat purchases by 15%"}'
3. Watch the terminal — you should see tool calls printing
4. Check DB: GET /api/campaigns — campaign should appear
5. GET /api/campaigns/{id}/stats — check stats

### Afternoon (2 hours)
6. Debug any tool errors (most common: empty DB, wrong cluster names)
7. Run the agent 2-3 times with different goals
8. Verify callbacks are updating campaign stats

### Evening (2 hours)
9. Test the full SSE stream — the frontend will use this
   Use browser: open http://localhost:8000/api/agent/run in a tab
   (or use a tool like Insomnia with streaming support)

END OF DAY 2 CHECKPOINT:
✅ Agent runs all 7 steps successfully
✅ Campaign created and launched in DB
✅ Callbacks received and stats updating
✅ SSE stream working

---

## Day 3 — Frontend
GOAL: Full UI working, agent steps visible, dashboard live

### Morning (3 hours)
1. cd frontend && npm install && npm run dev
2. Visit http://localhost:5173 — should see the app
3. Click "Load Demo Data" — seeds customers
4. Type goal and click "Launch AI Strategist"
5. Watch steps appear in real-time

### Afternoon (3 hours)
6. Navigate to Dashboard — verify charts show data
7. Navigate to Campaigns — verify campaign cards show
8. Navigate to Customers — verify DNA clusters shown
9. Fix any styling issues (colors, spacing, overflow)

### Evening (2 hours)
10. Polish UI:
    - Make sure the step-by-step animation looks smooth
    - Verify live stats update without page refresh
    - Test the "Set a new goal" reset flow
11. Add VITE_API_URL to frontend/.env if needed:
    VITE_API_URL=http://localhost:8000

END OF DAY 3 CHECKPOINT:
✅ Full flow working: goal → steps → campaign → callbacks → dashboard
✅ All 4 pages working
✅ Real-time stat updates working
✅ UI looks polished

---

## Day 4 — Deploy + Record
GOAL: Live URL, GitHub repo, 5-min video

### Morning (3 hours) — DEPLOY

#### Backend on Railway (recommended — free tier)
1. Go to railway.app, sign up
2. "New Project" → "Deploy from GitHub"
3. Select your backend folder
4. Add environment variables in Railway dashboard:
   - ANTHROPIC_API_KEY=your-key
   - CHANNEL_SERVICE_URL=https://your-channel-service.railway.app
   - CRM_CALLBACK_URL=https://your-backend.railway.app/api/receipts/callback
   - DATABASE_URL=sqlite+aiosqlite:///./xeno_crm.db
5. Railway gives you a URL like: https://xeno-backend.up.railway.app

#### Channel Service on Railway (second service)
6. Create another Railway project for channel-service
7. Set CALLBACK_URL to your backend URL

#### Frontend on Vercel
8. Go to vercel.com
9. Import frontend GitHub repo
10. Add env var: VITE_API_URL=https://your-backend.railway.app
11. Deploy → get URL like: https://xeno-frontend.vercel.app

### Afternoon (2 hours) — RECORD VIDEO

Video structure (5-6 minutes):
00:00 - 00:30: "I built an AI Marketing Strategist — not a CRM, not a chatbot..."
                Show the landing page
00:30 - 02:00: Full demo
                - Load demo data
                - Enter goal: "Increase repeat purchases by 15%"
                - Watch ALL 7 agent steps execute live
                - Show DNA clusters appearing
                - Show campaign launching
                - Switch to Dashboard — show callbacks updating in real-time
02:00 - 03:00: Architecture
                - Draw the two-service diagram
                - Explain the callback loop
                - "This is how real WhatsApp/SMS providers work"
03:00 - 04:00: Code walkthrough
                - Show marketing_agent.py — the tool calling loop
                - Show receipts.py — the callback handler
                - Show the channel service simulation
04:00 - 05:00: AI-native workflow
                - "I used Claude to build this product"
                - Show your prompting approach
                - Mention tool calling, agentic loop concepts
05:00 - 05:30: Tradeoffs
                - "No auth — would add JWT in production"
                - "Rule-based clustering — ML at scale"
                - "SQLite — PostgreSQL with read replicas at scale"

### Evening — SUBMIT
1. Push all code to GitHub (TWO repos: backend, frontend)
2. Make sure repos are PUBLIC
3. Test the live URLs one more time
4. Submit the form with:
   - Frontend URL (Vercel)
   - Backend GitHub link
   - Frontend GitHub link  
   - Video link (YouTube unlisted or Loom)
   - Walkthrough transcript

---

## Common Issues & Fixes

### "No customers found" when agent runs
→ Forgot to seed! POST /api/seed/customers first

### Agent step fails with API error
→ Check ANTHROPIC_API_KEY is set in .env
→ Run: echo $ANTHROPIC_API_KEY in terminal

### Campaign stats not updating
→ Check channel service is running on port 8001
→ Check CRM_CALLBACK_URL points to correct host
→ On Railway/Render: use the deployed URL not localhost

### CORS error in browser
→ Backend allows all origins — check the URL in frontend .env
→ Make sure VITE_API_URL doesn't have trailing slash

### SQLite on Railway fails
→ SQLite data resets on redeploy (stateless containers)
→ Use Railway's PostgreSQL addon or Supabase free tier
→ Change DATABASE_URL to: postgresql+asyncpg://...
→ pip install asyncpg

