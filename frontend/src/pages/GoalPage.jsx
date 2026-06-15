// GoalPage.jsx
// THE MAIN PAGE — where the marketer enters their goal
// and watches the AI agent work step by step
// This is what you demo first — the most impressive part

import { useState, useRef, useEffect } from 'react'
import { ArrowRight, Sparkles, Brain, Target, MessageSquare, Send, BarChart2, Lightbulb, CheckCircle, Loader2, Zap, AlertCircle } from 'lucide-react'
import { BASE_URL_EXPORT } from '../services/api'

const EXAMPLE_GOALS = [
  "Increase repeat purchases by 15%",
  "Re-engage customers who haven't bought in 90 days",
  "Reward our top 20% spenders with an exclusive offer",
  "Boost revenue from loyal customers this month",
]

// Maps tool names to human-readable step info
const STEP_META = {
  analyze_customer_database: { icon: Brain, label: "Analyzing customer database", color: "#4da8ff" },
  create_dna_clusters: { icon: Target, label: "Creating Shopper DNA clusters", color: "#7c6fff" },
  recommend_campaign_strategy: { icon: Lightbulb, label: "Recommending campaign strategy", color: "#ffcc4d" },
  generate_campaign_message: { icon: MessageSquare, label: "Generating personalized message", color: "#2dd4a0" },
  launch_campaign: { icon: Send, label: "Launching campaign", color: "#ff6eb4" },
  get_campaign_performance: { icon: BarChart2, label: "Tracking performance", color: "#f59e0b" },
  generate_strategic_recommendation: { icon: Sparkles, label: "Generating strategic insights", color: "#7c6fff" },
}

const DNA_COLORS = {
  "Premium Buyers": "#f59e0b",
  "Loyal Customers": "#10b981",
  "At-Risk Customers": "#ef4444",
  "Discount Hunters": "#8b5cf6",
  "New Customers": "#3b82f6",
}

export default function GoalPage() {
  const [goal, setGoal] = useState('')
  const [isRunning, setIsRunning] = useState(false)
  const [steps, setSteps] = useState([])
  const [currentTool, setCurrentTool] = useState(null)
  const [campaignId, setCampaignId] = useState(null)
  const [finalMessage, setFinalMessage] = useState(null)
  const [error, setError] = useState(null)
  const [seeding, setSeeding] = useState(false)
  const stepsEndRef = useRef(null)

  useEffect(() => {
    stepsEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [steps, currentTool])

  const handleSeed = async () => {
    setSeeding(true)
    try {
      const res = await fetch(`${BASE_URL_EXPORT}/api/seed/customers?count=200`, { method: 'POST' })
      const data = await res.json()
      alert(data.message || 'Data seeded!')
    } catch (e) {
      alert('Seed error: ' + e.message)
    } finally { setSeeding(false) }
  }

  const handleRun = async () => {
    if (!goal.trim()) return
    setIsRunning(true)
    setSteps([])
    setCurrentTool(null)
    setCampaignId(null)
    setFinalMessage(null)
    setError(null)

    try {
      // Use fetch with streaming for SSE
      const response = await fetch(`${BASE_URL_EXPORT}/api/agent/run`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ goal, brand_name: 'PureGlow Beauty' })
      })

      const reader = response.body.getReader()
      const decoder = new TextDecoder()

      while (true) {
        const { done, value } = await reader.read()
        if (done) break

        const chunk = decoder.decode(value)
        const lines = chunk.split('\n')

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            try {
              const event = JSON.parse(line.slice(6))
              handleAgentEvent(event)
            } catch (e) { /* skip parse errors */ }
          }
        }
      }
    } catch (e) {
      setError(e.message)
    } finally {
      setIsRunning(false)
      setCurrentTool(null)
    }
  }

  const handleAgentEvent = (event) => {
    if (event.type === 'start') return

    if (event.type === 'step_start') {
      setCurrentTool(event.tool)
    }

    if (event.type === 'step_complete') {
      setCurrentTool(null)
      if (event.campaign_id) setCampaignId(event.campaign_id)
      setSteps(prev => [...prev, {
        tool: event.tool,
        result: event.result,
        step: event.step
      }])
    }

    if (event.type === 'complete') {
      setFinalMessage(event.message)
      if (event.campaign_id) setCampaignId(event.campaign_id)
    }

    if (event.type === 'error') {
      setError(event.message)
    }
  }

  const hasStarted = steps.length > 0 || isRunning
  const isDone = finalMessage !== null

  return (
    <div style={{ maxWidth: 800, margin: '0 auto' }}>
      {/* Header */}
      <div style={{ marginBottom: 40 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 12 }}>
          <div style={{ padding: '6px 14px', borderRadius: 20, background: 'var(--accent-dim)', color: 'var(--accent)', fontSize: 12, fontWeight: 600 }}>
            AI MARKETING STRATEGIST
          </div>
        </div>
        <h1 style={{ fontSize: 36, fontWeight: 700, lineHeight: 1.2, marginBottom: 12 }}>
          What's your<br />
          <span style={{ color: 'var(--accent)' }}>business goal?</span>
        </h1>
        <p style={{ color: 'var(--text-secondary)', fontSize: 16, lineHeight: 1.6 }}>
          Describe what you want to achieve. The AI will analyze your customer base,
          create audience segments, generate campaigns, and track results — automatically.
        </p>
      </div>

      {/* Seed data button */}
      {!hasStarted && (
        <div style={{ marginBottom: 24, padding: 16, background: 'var(--bg-elevated)', borderRadius: 12, border: '1px solid var(--border)', display: 'flex', alignItems: 'center', gap: 12 }}>
          <div style={{ fontSize: 20 }}>🌱</div>
          <div style={{ flex: 1 }}>
            <div style={{ fontWeight: 600, fontSize: 13 }}>First time? Load demo data</div>
            <div style={{ color: 'var(--text-muted)', fontSize: 12 }}>Seeds 200 realistic customers + order history for PureGlow Beauty brand</div>
          </div>
          <button className="btn btn-secondary" onClick={handleSeed} disabled={seeding} style={{ fontSize: 12 }}>
            {seeding ? <Loader2 size={14} style={{ animation: 'spin 1s linear infinite' }} /> : null}
            {seeding ? 'Seeding...' : 'Load Demo Data'}
          </button>
        </div>
      )}

      {/* Goal Input */}
      {!hasStarted && (
        <div>
          <div style={{
            background: 'var(--bg-card)', border: '1px solid var(--border-bright)',
            borderRadius: 16, padding: 4, marginBottom: 16,
            transition: 'border-color 0.2s',
          }}>
            <textarea
              value={goal}
              onChange={e => setGoal(e.target.value)}
              onKeyDown={e => e.key === 'Enter' && !e.shiftKey && (e.preventDefault(), handleRun())}
              placeholder="e.g. Increase repeat purchases by 15%"
              style={{
                width: '100%', minHeight: 100, background: 'transparent',
                border: 'none', outline: 'none', padding: '16px 20px',
                color: 'var(--text-primary)', fontSize: 18, fontFamily: 'Space Grotesk',
                fontWeight: 500, resize: 'none'
              }}
            />
            <div style={{ display: 'flex', justifyContent: 'flex-end', padding: '8px 12px' }}>
              <button className="btn btn-primary" onClick={handleRun} disabled={!goal.trim()}>
                <Zap size={16} />
                Launch AI Strategist
                <ArrowRight size={16} />
              </button>
            </div>
          </div>

          {/* Example goals */}
          <div>
            <div style={{ fontSize: 12, color: 'var(--text-muted)', marginBottom: 10 }}>Try an example:</div>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
              {EXAMPLE_GOALS.map(g => (
                <button key={g} onClick={() => setGoal(g)} style={{
                  padding: '8px 14px', borderRadius: 20,
                  background: 'var(--bg-elevated)', border: '1px solid var(--border)',
                  color: 'var(--text-secondary)', fontSize: 12, cursor: 'pointer',
                  transition: 'all 0.15s',
                }}
                  onMouseEnter={e => { e.target.style.borderColor = 'var(--accent)'; e.target.style.color = 'var(--accent)' }}
                  onMouseLeave={e => { e.target.style.borderColor = 'var(--border)'; e.target.style.color = 'var(--text-secondary)' }}
                >
                  {g}
                </button>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Goal display when running */}
      {hasStarted && (
        <div style={{
          padding: '16px 20px', background: 'var(--accent-dim)', borderRadius: 12,
          border: '1px solid var(--accent-glow)', marginBottom: 32,
          display: 'flex', alignItems: 'center', gap: 12
        }}>
          <Target size={18} color="var(--accent)" />
          <div>
            <div style={{ fontSize: 11, color: 'var(--accent)', fontWeight: 600, marginBottom: 2 }}>GOAL</div>
            <div style={{ fontWeight: 600, fontSize: 15 }}>{goal}</div>
          </div>
        </div>
      )}

      {/* Agent Steps */}
      {hasStarted && (
        <div style={{ marginBottom: 32 }}>
          <div style={{ fontSize: 12, color: 'var(--text-muted)', fontWeight: 600, marginBottom: 20, letterSpacing: '0.05em' }}>
            AI EXECUTION TRACE
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: 0 }}>
            {steps.map((step, i) => (
              <StepCard key={i} step={step} index={i} />
            ))}

            {/* Currently running step */}
            {currentTool && (
              <div className="slide-in" style={{ display: 'flex', gap: 16, alignItems: 'flex-start', padding: '16px 0' }}>
                <div style={{
                  width: 36, height: 36, borderRadius: 10, flexShrink: 0,
                  background: 'var(--bg-elevated)', border: '1px solid var(--border-bright)',
                  display: 'flex', alignItems: 'center', justifyContent: 'center'
                }}>
                  <Loader2 size={16} color="var(--accent)" style={{ animation: 'spin 1s linear infinite' }} />
                </div>
                <div style={{ paddingTop: 8 }}>
                  <div style={{ color: 'var(--text-secondary)', fontSize: 13 }}>
                    {STEP_META[currentTool]?.label || currentTool}...
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Final Recommendation */}
      {isDone && (
        <div className="slide-in" style={{
          background: 'linear-gradient(135deg, #7c6fff15, #2dd4a015)',
          border: '1px solid var(--accent-glow)', borderRadius: 16, padding: 24, marginBottom: 24
        }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 16 }}>
            <Sparkles size={18} color="var(--accent)" />
            <span style={{ fontWeight: 700, fontSize: 15, color: 'var(--accent)' }}>Strategic Recommendation</span>
          </div>
          <p style={{ color: 'var(--text-primary)', lineHeight: 1.7, fontSize: 14 }}>{finalMessage}</p>
          {campaignId && (
            <div style={{ marginTop: 16, padding: '12px 16px', background: 'var(--bg-card)', borderRadius: 10, display: 'flex', alignItems: 'center', gap: 10 }}>
              <div style={{ width: 8, height: 8, borderRadius: '50%', background: 'var(--green)' }} className="pulse" />
              <span style={{ fontSize: 13, color: 'var(--text-secondary)' }}>Campaign live — tracking callbacks in real-time</span>
              <span style={{ marginLeft: 'auto', fontSize: 12, color: 'var(--text-muted)' }}>ID: {campaignId.slice(0, 8)}...</span>
            </div>
          )}
        </div>
      )}

      {/* Error */}
      {error && (
        <div style={{ padding: 16, background: 'var(--red-dim)', borderRadius: 12, border: '1px solid var(--red)', display: 'flex', gap: 10 }}>
          <AlertCircle size={16} color="var(--red)" style={{ flexShrink: 0, marginTop: 2 }} />
          <div style={{ color: 'var(--red)', fontSize: 13 }}>{error}</div>
        </div>
      )}

      {/* New goal button */}
      {isDone && (
        <button className="btn btn-secondary" onClick={() => {
          setGoal(''); setSteps([]); setCurrentTool(null)
          setCampaignId(null); setFinalMessage(null); setError(null)
        }}>
          <ArrowRight size={14} />
          Set a new goal
        </button>
      )}

      <div ref={stepsEndRef} />

      <style>{`@keyframes spin { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }`}</style>
    </div>
  )
}

function StepCard({ step, index }) {
  const meta = STEP_META[step.tool] || { icon: CheckCircle, label: step.tool, color: '#7c6fff' }
  const Icon = meta.icon
  const result = step.result

  return (
    <div className="slide-in" style={{ display: 'flex', gap: 16, padding: '16px 0', borderBottom: '1px solid var(--border)', position: 'relative' }}>
      {/* Connector line */}
      <div style={{ position: 'absolute', left: 17, top: 52, bottom: 0, width: 2, background: 'var(--border)' }} />
      
      <div style={{
        width: 36, height: 36, borderRadius: 10, flexShrink: 0,
        background: meta.color + '22', border: `1px solid ${meta.color}44`,
        display: 'flex', alignItems: 'center', justifyContent: 'center', position: 'relative', zIndex: 1
      }}>
        <Icon size={16} color={meta.color} />
      </div>

      <div style={{ flex: 1, minWidth: 0 }}>
        <div style={{ fontWeight: 600, fontSize: 13, marginBottom: 8 }}>{meta.label}</div>
        <StepResult tool={step.tool} result={result} />
      </div>
    </div>
  )
}

function StepResult({ tool, result }) {
  if (!result) return null

  if (tool === 'analyze_customer_database') {
    return (
      <div style={{ display: 'flex', gap: 12, flexWrap: 'wrap' }}>
        {[
          ['Total Customers', result.total_customers],
          ['Avg LTV', `₹${(result.avg_lifetime_value || 0).toLocaleString()}`],
          ['At-Risk', result.at_risk_customers],
          ['Premium', result.premium_customers],
        ].map(([label, value]) => (
          <div key={label} style={{ padding: '8px 14px', background: 'var(--bg-elevated)', borderRadius: 8, border: '1px solid var(--border)' }}>
            <div style={{ fontSize: 11, color: 'var(--text-muted)' }}>{label}</div>
            <div style={{ fontSize: 16, fontWeight: 700 }}>{value}</div>
          </div>
        ))}
      </div>
    )
  }

  if (tool === 'create_dna_clusters' && result.clusters) {
    return (
      <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
        {result.clusters.map(c => (
          <div key={c.name} style={{
            padding: '8px 14px', borderRadius: 8, fontSize: 12,
            background: (DNA_COLORS[c.name] || '#7c6fff') + '22',
            border: `1px solid ${(DNA_COLORS[c.name] || '#7c6fff')}44`,
            color: DNA_COLORS[c.name] || '#7c6fff'
          }}>
            <span style={{ fontWeight: 700 }}>{c.count}</span> {c.name} ({c.percentage}%)
          </div>
        ))}
      </div>
    )
  }

  if (tool === 'recommend_campaign_strategy') {
    return (
      <div style={{ padding: '12px 16px', background: 'var(--bg-elevated)', borderRadius: 10, border: '1px solid var(--border)', fontSize: 13 }}>
        <div style={{ marginBottom: 6 }}>
          <span style={{ color: 'var(--text-muted)' }}>Target: </span>
          <span style={{ fontWeight: 600 }}>{result.target_cluster}</span>
          <span style={{ color: 'var(--text-muted)', marginLeft: 12 }}>Channel: </span>
          <span style={{ fontWeight: 600, textTransform: 'capitalize' }}>{result.recommended_channel}</span>
        </div>
        <div style={{ color: 'var(--text-secondary)', fontSize: 12 }}>{result.reasoning}</div>
      </div>
    )
  }

  if (tool === 'generate_campaign_message') {
    return (
      <div style={{ padding: '12px 16px', background: 'var(--bg-elevated)', borderRadius: 10, border: '1px solid var(--border)', fontStyle: 'italic', color: 'var(--text-secondary)', fontSize: 13, lineHeight: 1.6 }}>
        "{result.message_template}"
      </div>
    )
  }

  if (tool === 'launch_campaign') {
    return (
      <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
        <div style={{ width: 8, height: 8, borderRadius: '50%', background: 'var(--green)' }} className="pulse" />
        <span style={{ fontSize: 13, color: 'var(--green)', fontWeight: 600 }}>
          {result.messages_sent} messages sent via {result.channel || 'channel'}
        </span>
      </div>
    )
  }

  if (tool === 'get_campaign_performance') {
    return (
      <div style={{ display: 'flex', gap: 12, flexWrap: 'wrap' }}>
        {[
          ['Sent', result.sent, '#4da8ff'],
          ['Delivered', result.delivered, '#2dd4a0'],
          ['Opened', result.opened, '#7c6fff'],
          ['Clicked', result.clicked, '#f59e0b'],
        ].map(([label, value, color]) => (
          <div key={label} style={{ padding: '8px 14px', background: 'var(--bg-elevated)', borderRadius: 8, border: `1px solid ${color}44` }}>
            <div style={{ fontSize: 11, color: 'var(--text-muted)' }}>{label}</div>
            <div style={{ fontSize: 16, fontWeight: 700, color }}>{value ?? 0}</div>
          </div>
        ))}
      </div>
    )
  }

  return (
    <div style={{ fontSize: 12, color: 'var(--text-secondary)', padding: '8px 12px', background: 'var(--bg-elevated)', borderRadius: 8 }}>
      {result.message || result.analysis || JSON.stringify(result).slice(0, 120) + '...'}
    </div>
  )
}
