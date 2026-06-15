import { useQuery } from '@tanstack/react-query'
import { api } from '../services/api'
import { useParams } from 'react-router-dom'

const DNA_COLORS = {
  "Premium Buyers": "#f59e0b", "Loyal Customers": "#10b981",
  "At-Risk Customers": "#ef4444", "Discount Hunters": "#8b5cf6", "New Customers": "#3b82f6",
}

export default function CampaignsPage() {
  const { data: campaigns, isLoading } = useQuery({
    queryKey: ['campaigns'], queryFn: api.getCampaigns, refetchInterval: 5000
  })

  if (isLoading) return <div style={{ color: 'var(--text-muted)', padding: 40 }}>Loading...</div>

  return (
    <div>
      <div style={{ marginBottom: 32 }}>
        <h1 style={{ fontSize: 28, fontWeight: 700, marginBottom: 6 }}>Campaigns</h1>
        <p style={{ color: 'var(--text-secondary)' }}>All campaigns created by the AI Strategist</p>
      </div>

      {!campaigns?.length ? (
        <div className="card" style={{ textAlign: 'center', padding: 60, color: 'var(--text-muted)' }}>
          No campaigns yet. Go to AI Strategist and enter a goal.
        </div>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
          {campaigns.map(c => <CampaignCard key={c.id} campaign={c} />)}
        </div>
      )}
    </div>
  )
}

function CampaignCard({ campaign: c }) {
  const { data: stats } = useQuery({
    queryKey: ['campaign-stats', c.id],
    queryFn: () => api.getCampaignStats(c.id),
    refetchInterval: c.status === 'running' ? 3000 : false
  })

  const s = stats || c
  const sent = s.total_sent || 0
  const delivered = s.total_delivered || 0
  const opened = s.total_opened || 0
  const clicked = s.total_clicked || 0

  return (
    <div className="card" style={{ borderLeft: `3px solid ${DNA_COLORS[c.target_cluster] || '#7c6fff'}` }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: 16 }}>
        <div>
          <div style={{ fontWeight: 700, fontSize: 16, marginBottom: 4 }}>{c.name}</div>
          <div style={{ fontSize: 12, color: 'var(--text-muted)' }}>Goal: {c.goal}</div>
        </div>
        <span style={{ fontSize: 11, padding: '4px 10px', borderRadius: 20,
          background: c.status === 'running' ? 'var(--green-dim)' : 'var(--bg-elevated)',
          color: c.status === 'running' ? 'var(--green)' : 'var(--text-muted)' }}>
          {c.status === 'running' && <span style={{ marginRight: 4 }}>●</span>}{c.status}
        </span>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(5, 1fr)', gap: 12, marginBottom: 16 }}>
        {[
          ['Sent', sent, '#4da8ff'], ['Delivered', delivered, '#2dd4a0'],
          ['Opened', opened, '#7c6fff'], ['Clicked', clicked, '#f59e0b'],
          ['Purchased', s.total_purchased || 0, '#ff6eb4']
        ].map(([label, value, color]) => (
          <div key={label} style={{ padding: '12px', background: 'var(--bg-elevated)', borderRadius: 10, textAlign: 'center' }}>
            <div style={{ fontSize: 20, fontWeight: 700, color }}>{value}</div>
            <div style={{ fontSize: 11, color: 'var(--text-muted)', marginTop: 2 }}>{label}</div>
          </div>
        ))}
      </div>

      {/* Progress bars */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
        {[
          ['Delivery Rate', sent > 0 ? delivered/sent : 0, '#2dd4a0'],
          ['Open Rate', delivered > 0 ? opened/delivered : 0, '#7c6fff'],
          ['CTR', opened > 0 ? clicked/opened : 0, '#f59e0b'],
        ].map(([label, rate, color]) => (
          <div key={label} style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
            <div style={{ width: 90, fontSize: 11, color: 'var(--text-muted)' }}>{label}</div>
            <div style={{ flex: 1, height: 6, background: 'var(--bg-elevated)', borderRadius: 3, overflow: 'hidden' }}>
              <div style={{ height: '100%', width: `${Math.min(rate * 100, 100)}%`, background: color, borderRadius: 3, transition: 'width 0.5s' }} />
            </div>
            <div style={{ width: 40, fontSize: 12, fontWeight: 600, color, textAlign: 'right' }}>{(rate * 100).toFixed(1)}%</div>
          </div>
        ))}
      </div>

      {c.ai_reasoning && (
        <div style={{ marginTop: 16, padding: '12px 14px', background: 'var(--accent-dim)', borderRadius: 8, fontSize: 12, color: 'var(--text-secondary)', borderLeft: '2px solid var(--accent)' }}>
          <span style={{ color: 'var(--accent)', fontWeight: 600 }}>AI Reasoning: </span>{c.ai_reasoning}
        </div>
      )}
    </div>
  )
}
