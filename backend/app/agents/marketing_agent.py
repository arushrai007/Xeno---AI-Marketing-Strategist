# agents/marketing_agent.py
# THE HEART OF THE PRODUCT — The AI Marketing Strategist
#
# This is where Claude becomes an agent with tools.
# Instead of just answering questions, Claude DECIDES what to DO.
#
# HOW TOOL CALLING WORKS:
# 1. We define tools (functions Claude can call)
# 2. We send Claude the goal + tools
# 3. Claude responds with: "call tool X with args Y"
# 4. We run the tool, get the result
# 5. We send the result back to Claude
# 6. Claude decides next step
# 7. Repeat until Claude says "I'm done"


import json
from datetime import datetime, timedelta
from pydoc import text
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from google import genai
from app.core.config import settings
from app.models.customer import Customer
from app.models.campaign import Campaign
from app.models.message import Message
from app.models.agent_run import AgentRun
from app.services.campaign_service import CampaignService

client = genai.Client(api_key=settings.GEMINI_API_KEY)  # Initialize Gemini client with API key
# ============================================================
# TOOL DEFINITIONS
# These are what we give to Claude.
# Claude reads the "description" to understand what each tool does.
# Claude reads "input_schema" to know what parameters to pass.
# ============================================================

TOOLS = [
    {
        "name": "analyze_customer_database",
        "description": """Analyze the customer database to understand the current state.
        Returns key metrics: total customers, revenue stats, purchase frequency,
        inactive customer count, channel distribution, and recent trends.
        Call this FIRST before doing anything else.""",
        "input_schema": {
            "type": "object",
            "properties": {},
            "required": []
        }
    },
    {
        "name": "create_dna_clusters",
        "description": """Segment all customers into Shopper DNA clusters based on their
        purchase behavior. Creates clusters like:
        - Premium Buyers: high spend, frequent purchases
        - Loyal Customers: consistent buyers, medium spend
        - At-Risk Customers: previously active, haven't bought recently
        - Discount Hunters: buy primarily during sales
        - New Customers: recent first purchase
        Returns cluster definitions and customer counts.""",
        "input_schema": {
            "type": "object",
            "properties": {},
            "required": []
        }
    },
    {
        "name": "recommend_campaign_strategy",
        "description": """Based on the business goal and DNA clusters, recommend the
        best campaign strategy. Returns: target cluster, campaign type,
        recommended channel, and reasoning.""",
        "input_schema": {
            "type": "object",
            "properties": {
                "goal": {
                    "type": "string",
                    "description": "The business goal to achieve"
                },
                "clusters": {
                    "type": "array",
                    "description": "List of DNA cluster names and counts"
                }
            },
            "required": ["goal", "clusters"]
        }
    },
    {
        "name": "generate_campaign_message",
        "description": """Generate a personalized message template for the campaign.
        The template uses {name} for customer name, {offer} for personalized offer.
        Creates different tones for different DNA clusters.""",
        "input_schema": {
            "type": "object",
            "properties": {
                "cluster_name": {
                    "type": "string",
                    "description": "The DNA cluster this message is for"
                },
                "campaign_type": {
                    "type": "string",
                    "description": "Type: win_back, upsell, loyalty_reward, flash_sale"
                },
                "channel": {
                    "type": "string",
                    "description": "Channel: whatsapp, sms, email"
                },
                "brand_name": {
                    "type": "string",
                    "description": "Brand name to include in message"
                }
            },
            "required": ["cluster_name", "campaign_type", "channel", "brand_name"]
        }
    },
    {
        "name": "launch_campaign",
        "description": """Create and launch the campaign in the database.
        Sends messages to all customers in the target cluster.
        Returns campaign ID and number of messages sent.""",
        "input_schema": {
            "type": "object",
            "properties": {
                "campaign_name": {"type": "string"},
                "target_cluster": {"type": "string"},
                "channel": {"type": "string"},
                "message_template": {"type": "string"},
                "goal": {"type": "string"},
                "ai_reasoning": {"type": "string"}
            },
            "required": ["campaign_name", "target_cluster", "channel", "message_template", "goal"]
        }
    },
    {
        "name": "get_campaign_performance",
        "description": """Get real-time performance stats for a campaign.
        Returns: sent, delivered, failed, opened, clicked, purchased counts and rates.""",
        "input_schema": {
            "type": "object",
            "properties": {
                "campaign_id": {
                    "type": "string",
                    "description": "The campaign ID to check"
                }
            },
            "required": ["campaign_id"]
        }
    },
    {
        "name": "generate_strategic_recommendation",
        "description": """Analyze campaign performance and generate strategic next steps.
        Returns a markdown-formatted recommendation with insights and next actions.""",
        "input_schema": {
            "type": "object",
            "properties": {
                "campaign_id": {"type": "string"},
                "goal": {"type": "string"},
                "performance_data": {"type": "object"}
            },
            "required": ["campaign_id", "goal"]
        }
    }
]


# ============================================================
# TOOL EXECUTION
# When Claude says "call tool X", this function runs the right code
# ============================================================

class MarketingAgent:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.campaign_service = CampaignService(db)

    async def execute_tool(self, tool_name: str, tool_input: dict) -> dict:
        """Routes tool calls to the right function"""
        handlers = {
            "analyze_customer_database": self._analyze_customers,
            "create_dna_clusters": self._create_dna_clusters,
            "recommend_campaign_strategy": self._recommend_strategy,
            "generate_campaign_message": self._generate_message,
            "launch_campaign": self._launch_campaign,
            "get_campaign_performance": self._get_performance,
            "generate_strategic_recommendation": self._generate_recommendation
        }
        handler = handlers.get(tool_name)
        if not handler:
            return {"error": f"Unknown tool: {tool_name}"}
        return await handler(**tool_input)

    async def _analyze_customers(self) -> dict:
        """Queries DB for customer stats"""
        # Count total customers
        total = await self.db.scalar(select(func.count(Customer.id)))
        
        # Average spend
        avg_spend = await self.db.scalar(select(func.avg(Customer.total_spend))) or 0
        
        # Count customers who haven't ordered in 90 days (at-risk)
        ninety_days_ago = datetime.utcnow() - timedelta(days=90)
        at_risk = await self.db.scalar(
            select(func.count(Customer.id)).where(
                and_(
                    Customer.last_order_date < ninety_days_ago,
                    Customer.order_count > 0
                )
            )
        ) or 0
        
        # High value customers (top 20% by spend)
        high_value_threshold = avg_spend * 2
        premium = await self.db.scalar(
            select(func.count(Customer.id)).where(Customer.total_spend > high_value_threshold)
        ) or 0
        
        return {
            "total_customers": total,
            "avg_lifetime_value": round(avg_spend, 2),
            "at_risk_customers": at_risk,
            "premium_customers": premium,
            "analysis": f"Database has {total} customers. {at_risk} are at risk of churning. {premium} are premium buyers."
        }

    async def _create_dna_clusters(self) -> dict:
        """Assigns customers to DNA clusters based on behavior rules"""
        # Fetch all customers
        result = await self.db.execute(select(Customer))
        customers = result.scalars().all()
        
        if not customers:
            return {"error": "No customers in database"}
        
        # Calculate thresholds
        spends = [c.total_spend for c in customers if c.total_spend > 0]
        avg_spend = sum(spends) / len(spends) if spends else 0
        high_spend = avg_spend * 1.8
        
        now = datetime.utcnow()
        ninety_days = now - timedelta(days=90)
        thirty_days = now - timedelta(days=30)
        
        cluster_counts = {
            "Premium Buyers": 0,
            "Loyal Customers": 0,
            "At-Risk Customers": 0,
            "Discount Hunters": 0,
            "New Customers": 0
        }
        
        for customer in customers:
            # Premium: high spend AND frequent buyer
            if customer.total_spend > high_spend and customer.order_count >= 3:
                cluster = "Premium Buyers"
            # New: first order within 30 days
            elif customer.last_order_date and customer.last_order_date > thirty_days and customer.order_count <= 2:
                cluster = "New Customers"
            # At-Risk: used to buy, gone quiet
            elif customer.last_order_date and customer.last_order_date < ninety_days and customer.order_count >= 2:
                cluster = "At-Risk Customers"
            # Loyal: consistent medium-value buyers
            elif customer.order_count >= 3 and customer.total_spend > avg_spend * 0.6:
                cluster = "Loyal Customers"
            # Discount Hunters: buy often but low value (avg order value is low)
            elif customer.order_count >= 2 and customer.avg_order_value and customer.avg_order_value < avg_spend * 0.4:
                cluster = "Discount Hunters"
            else:
                cluster = "New Customers"
            
            # Update customer in DB
            customer.dna_cluster = cluster
            cluster_counts[cluster] = cluster_counts.get(cluster, 0) + 1
        
        await self.db.commit()
        
        clusters = [
            {"name": k, "count": v, "percentage": round(v/len(customers)*100, 1)}
            for k, v in cluster_counts.items() if v > 0
        ]
        
        return {
            "clusters": clusters,
            "total_customers": len(customers),
            "message": f"Created {len(clusters)} DNA clusters from {len(customers)} customers"
        }

    async def _recommend_strategy(self, goal: str, clusters: list) -> dict:
        """Gemini AI decides marketing strategy"""

        print("\n🔥 AI STRATEGY FUNCTION CALLED 🔥\n")

        cluster_summary = "\n".join([
            f"- {cluster['name']}: {cluster['count']} customers"
            for cluster in clusters
        ])

        prompt = f"""
You are a senior CRM Growth Strategist.

Business Goal:
{goal}

Customer Persona Distribution:
{cluster_summary}

IMPORTANT:

You are free to choose ANY customer persona,
ANY campaign type,
and ANY communication channel.

Do NOT always choose At-Risk Customers.

Choose the segment with the highest probability
of achieving the business goal.

Analyze:
- Customer personas
- Business objective
- Revenue opportunity
- Engagement potential

Determine:

1. Best target customer segment
2. Best campaign type
3. Best communication channel
4. Why this audience should be targeted
5. Why this channel should be used
6. Expected business impact

Return ONLY valid JSON:

{{
    "target_cluster": "",
    "campaign_type": "",
    "recommended_channel": "",
    "why_audience": "",
    "why_channel": "",
    "expected_impact": ""
}}
"""
        response = client.models.generate_content(
            model=settings.GEMINI_MODEL,
            contents=prompt,
            config={
                "response_mime_type": "application/json"
            }
        )

        import re

        text = response.text.strip()

        text = re.sub(r"^```json", "", text)
        text = re.sub(r"```$", "", text)
        text = text.strip()

        try:
            print("\n===== AI STRATEGY =====")
            print(text)
            print("=======================\n")

            strategy = json.loads(text)

            print("Parsed Strategy:", strategy)

            print("\nRETURNED KEYS:")
            print(strategy.keys())

            print("\n===== FINAL STRATEGY OBJECT =====")

            final_strategy = {
                "target_cluster": strategy.get(
                    "target_cluster",
                    "At-Risk Customers"
                ),

                "campaign_type": strategy.get(
                    "campaign_type",
                    "Win Back Campaign"
                ),

                "recommended_channel": strategy.get(
                    "recommended_channel",
                    "WhatsApp"
                ),

                "why_audience": strategy.get(
                    "why_audience",
                    "High recovery potential audience."
                ),

                "why_channel": strategy.get(
                    "why_channel",
                    "Best performing channel."
                ),

                "expected_impact": strategy.get(
                    "expected_impact",
                    "10-15% improvement."
                ),

                "reasoning": strategy.get(
                    "why_audience",
                    "AI generated strategy."
                )
            }

            print(final_strategy)
            print("=================================\n")

            return final_strategy

        except Exception as e:

            print("Gemini Strategy Parse Error:", e)
            print("Gemini Response:", text)

            return {
                "target_cluster": "At-Risk Customers",
                "campaign_type": "Win Back Campaign",
                "recommended_channel": "WhatsApp",
                "reasoning": "Fallback strategy due to parsing issue.",
                "expected_impact": "5-10% improvement"
            }
        
    async def _generate_message(
        self,
        cluster_name: str,
        campaign_type: str,
        channel: str,
        brand_name: str
    ) -> dict:

        print("\n🔥 GENERATE MESSAGE CALLED 🔥")
        print("Cluster:", cluster_name)
        print("Campaign:", campaign_type)
        print("Channel:", channel)

        prompt = f"""
You are a CRM marketing copywriter.

Brand Name: {brand_name}
Customer Segment: {cluster_name}
Campaign Type: {campaign_type}
Channel: {channel}

Generate a personalized marketing message.
Generate a REAL customer-facing marketing message.

Do not use placeholders.

Do not write:
[Customer Name]
[Product Name]
[X Website Link]

Assume:
Brand = Xeno

Create a complete message ready to send.

Keep it concise and engaging.
"""

        response = client.models.generate_content(
            model=settings.GEMINI_MODEL,
            contents=prompt
        )

        message_text = response.text.strip()

        return {
            "message_template": message_text,
            "channel": channel,
            "cluster": cluster_name,
            "campaign_type": campaign_type
        }
    
    async def _launch_campaign(
        self,
        campaign_name: str,
        target_cluster: str,
        channel: str,
        message_template: str,
        goal: str,
        ai_reasoning: str
    ) -> dict:

        print("\n🚀 LAUNCH CAMPAIGN CALLED 🚀")

        service = CampaignService(self.db)

        campaign_id = await service.create_and_launch(
            name=campaign_name,
            target_cluster=target_cluster,
            channel=channel,
            message_template=message_template,
            goal=goal,
            ai_reasoning=ai_reasoning
        )

        return {
            "campaign_id": campaign_id,
            "campaign_name": campaign_name,
            "target_cluster": target_cluster,
            "channel": channel,
            "status": "running"
        }
    async def run(self, goal: str, run_id: str) -> AsyncGenerator[dict, None]:
        """
        Runs the AI agent for a given goal.
        This is an async generator — it yields step updates as they happen.
        The frontend receives these updates in real-time via SSE.
        """
        messages = [{"role": "user", "content": f"""You are an AI Marketing Strategist.
        
The marketing manager's goal is: "{goal}"

Execute a complete marketing strategy by calling tools in this order:
1. analyze_customer_database — understand who we're working with
2. create_dna_clusters — segment customers by behavior  
3. recommend_campaign_strategy — pick the right campaign for this goal
4. generate_campaign_message — write the perfect message
5. launch_campaign — send the campaign
6. get_campaign_performance — check initial results
7. generate_strategic_recommendation — give strategic next steps

Be decisive. Don't ask for confirmation. Execute the full strategy."""}]

        step_number = 0
        campaign_id = None

        # The agentic loop
        # Keeps running until Claude stops calling tools
        try:

            # Step 1
            analysis = await self._analyze_customers()

            yield {
                "type": "step_complete",
                "step": 1,
                "tool": "analyze_customer_database",
                "result": analysis
            }

            # Step 2
            clusters = await self._create_dna_clusters()

            yield {
                "type": "step_complete",
                "step": 2,
                "tool": "create_dna_clusters",
                "result": clusters
            }

            # Step 3
            strategy = await self._recommend_strategy(
                goal,
                clusters["clusters"]
            )

            yield {
                "type": "step_complete",
                "step": 3,
                "tool": "recommend_campaign_strategy",
                "result": strategy
            }

            # Step 4
            message = await self._generate_message(
                cluster_name=strategy["target_cluster"],
                campaign_type=strategy["campaign_type"],
                channel=strategy["recommended_channel"],
                brand_name="Xeno"
            )

            yield {
                "type": "step_complete",
                "step": 4,
                "tool": "generate_campaign_message",
                "result": message
            }

            # Step 5
            launch = await self._launch_campaign(
                campaign_name=f"{strategy['campaign_type']} Campaign",
                target_cluster=strategy["target_cluster"],
                channel=strategy["recommended_channel"],
                message_template=message["message_template"],
                goal=goal,
                ai_reasoning=strategy["reasoning"]
            )

            campaign_id = launch["campaign_id"]

            yield {
                "type": "step_complete",
                "step": 5,
                "tool": "launch_campaign",
                "result": launch,
                "campaign_id": campaign_id
            }

            # Step 6
            performance = await self._get_performance(
                campaign_id
            )

            yield {
                "type": "step_complete",
                "step": 6,
                "tool": "get_campaign_performance",
                "result": performance,
                "campaign_id": campaign_id
            }

            # Step 7
            recommendation = await self._generate_recommendation(
                campaign_id,
                goal,
                performance
            )

            yield {
                "type": "step_complete",
                "step": 7,
                "tool": "generate_strategic_recommendation",
                "result": recommendation,
                "campaign_id": campaign_id
            }

            yield {
                "type": "complete",
                "step": 7,
                "message": "Strategy execution complete.",
                "campaign_id": campaign_id
            }

        except Exception as e:

            print("Agent Run Error:", e)

            yield {
                "type": "step_error",
                "error": str(e)
            }
    async def _get_performance(
        self,
        campaign_id: str
    ) -> dict:

        print("\n📊 GET PERFORMANCE CALLED 📊")

        result = await self.db.execute(
            select(Campaign).where(
                Campaign.id == campaign_id
            )
        )

        campaign = result.scalar_one_or_none()

        if not campaign:
            return {
                "error": "Campaign not found"
            }

        ctr = 0

        if campaign.total_opened > 0:
            ctr = round(
                (campaign.total_clicked / campaign.total_opened) * 100,
                2
            )

        return {
            "campaign_id": campaign.id,
            "sent": campaign.total_sent,
            "delivered": campaign.total_delivered,
            "opened": campaign.total_opened,
            "clicked": campaign.total_clicked,
            "purchased": campaign.total_purchased,
            "ctr": ctr
        }
    async def _generate_recommendation(
        self,
        campaign_id: str,
        goal: str,
        performance_data: dict
    ) -> dict:

        print("\n🎯 GENERATE RECOMMENDATION CALLED 🎯")

        prompt = f"""
Business Goal:
{goal}

Campaign Performance:
{performance_data}

Provide:
1. Key insight
2. What worked
3. Recommended next action
4. Expected outcome

Keep response under 150 words.
"""

        response = client.models.generate_content(
            model=settings.GEMINI_MODEL,
            contents=prompt
        )

        return {
            "recommendation": response.text.strip(),
            "performance": performance_data
        }

    async def _save_step(self, run_id: str, step_num: int, tool: str, inp: dict, out: dict):
        """Saves agent step to database for audit trail"""
        result = await self.db.execute(select(AgentRun).where(AgentRun.id == run_id))
        run = result.scalar_one_or_none()
        if run:
            steps = run.steps or []
            steps.append({
                "step": step_num,
                "tool": tool,
                "input": inp,
                "output": out,
                "timestamp": datetime.utcnow().isoformat()
            })
            run.steps = steps
            await self.db.commit()
