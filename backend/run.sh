#!/bin/bash
# Run both services
echo "Starting Xeno AI Marketing Strategist..."
echo ""
echo "1. Copy .env.example to .env and add your ANTHROPIC_API_KEY"
echo "2. Run: pip install -r requirements.txt"
echo "3. Start backend:      uvicorn app.main:app --reload --port 8000"
echo "4. Start channel svc:  cd ../channel-service && uvicorn app.main:app --reload --port 8001"
echo "5. Start frontend:     cd ../frontend && npm run dev"
echo ""
echo "Then open http://localhost:5173"
