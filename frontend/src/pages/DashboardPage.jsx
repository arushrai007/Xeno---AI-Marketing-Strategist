import { useQuery } from '@tanstack/react-query'
import { api } from '../services/api'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, PieChart, Pie, Cell, Legend } from 'recharts'
import { TrendingUp, Users, Send, MousePointer } from 'lucide-react'

const DNA_COLORS = {
  "Premium Buyers": "#f59e0b",
  "Loyal Customers": "#10b981",
  "At-Risk Customers": "#ef4444",
  "Discount Hunters": "#8b5cf6",
  "New Customers": "#3b82f6",
  "Unclassified": "#555570"
}

export default function DashboardPage() {
  const { data: overview } = useQuery({ queryKey: ['overview'], queryFn: api.getOverview, refetchInterval: 5000 })
  const { data: customerStats } = useQuery({ queryKey: ['customerStats'], queryFn: api.getCustomerStats, refetchInterval: 5000 })
  const { data: campaigns } = useQuery({ queryKey: ['campaigns'], queryFn: api.getCampaigns, refetchInterval: 3000 })

  const clusterData = customerStats?.clusters?.filter(c => c.cluster && c.cluster !== 'Unclassified').map(c => ({
    name: c.cluster, value: c.count, color: DNA_COLORS[c.cluster] || '#7c6fff'
  })) || []

  const campaignBarData = (campaigns || []).slice(0, 6).map(c => ({
    name: c.name?.slice(0, 15) + '...',
    sent: c.total_sent || 0,
    delivered: c.total_delivered || 0,
    opened: c.total_opened || 0,
    clicked: c.total_clicked || 0,
  }))

  return (
    <div>
      <div style={{ marginBottom: 32 }}>
        <h1 style={{ fontSize: 28, fontWeight: 700, marginBottom: 6 }}>Dashboard</h1>
        <p style={{ color: 'var(--text-secondary)' }}>Real-time campaign performance & customer analytics</p>
      </div>

      {/* KPI Cards */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 16, marginBottom: 32 }}>
        {[
          { label: 'Total Customers', value: customerStats?.total || 0, icon: Users, color: 'var(--accent)' },
          { label: 'Campaigns Run', value: overview?.total_campaigns || 0, icon: Send, color: 'var(--green)' },
          { label: 'Messages Sent', value: (overview?.total_messages_sent || 0).toLocaleString(), icon: TrendingUp, color: 'var(--yellow)' },
          { label: 'Avg CTR', value: `${overview?.overall_ctr || 0}%`, icon: MousePointer, color: 'var(--pink)' },
        ].map(({ label, value, icon: Icon, color }) => (
          <div key={label} className="card" style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
            <div style={{ width: 44, height: 44, borderRadius: 12, background: color + '22', display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0 }}>
              <Icon size={20} color={color} />
            </div>
            <div>
              <div style={{ color: 'var(--text-muted)', fontSize: 12 }}>{label}</div>
              <div style={{ fontSize: 24, fontWeight: 700 }}>{value}</div>
            </div>
          </div>
        ))}
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1.2fr 1fr', gap: 24, marginBottom: 24 }}>
        {/* Campaign Performance Chart */}
        <div className="card">
          <h3 style={{ marginBottom: 20, fontSize: 15 }}>Campaign Performance</h3>
          {campaignBarData.length > 0 ? (
            <ResponsiveContainer width="100%" height={220}>
              <BarChart data={campaignBarData} barSize={8}>
                <XAxis dataKey="name" tick={{ fill: 'var(--text-muted)', fontSize: 11 }} axisLine={false} tickLine={false} />
                <YAxis tick={{ fill: 'var(--text-muted)', fontSize: 11 }} axisLine={false} tickLine={false} />
                <Tooltip contentStyle={{ background: 'var(--bg-elevated)', border: '1px solid var(--border)', borderRadius: 8, color: 'var(--text-primary)' }} />
                <Bar dataKey="sent" fill="#4da8ff" radius={4} />
                <Bar dataKey="delivered" fill="#2dd4a0" radius={4} />
                <Bar dataKey="opened" fill="#7c6fff" radius={4} />
                <Bar dataKey="clicked" fill="#f59e0b" radius={4} />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <EmptyState message="Run a campaign to see performance" />
          )}
        </div>

        {/* DNA Cluster Distribution */}
        <div className="card">
          <h3 style={{ marginBottom: 20, fontSize: 15 }}>Shopper DNA Distribution</h3>
          {clusterData.length > 0 ? (
            <ResponsiveContainer width="100%" height={220}>
              <PieChart>
                <Pie data={clusterData} cx="50%" cy="50%" innerRadius={55} outerRadius={80} dataKey="value" paddingAngle={3}>
                  {clusterData.map((entry, i) => (
                    <Cell key={i} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip contentStyle={{ background: 'var(--bg-elevated)', border: '1px solid var(--border)', borderRadius: 8 }} />
                <Legend formatter={(value) => <span style={{ color: 'var(--text-secondary)', fontSize: 11 }}>{value}</span>} />
              </PieChart>
            </ResponsiveContainer>
          ) : (
            <EmptyState message="Run the AI agent to create DNA clusters" />
          )}
        </div>
      </div>

      {/* Live Campaigns */}
      <div className="card">
        <h3 style={{ marginBottom: 20, fontSize: 15 }}>Live Campaigns</h3>
        {campaigns?.length > 0 ? (
          <table style={{ width: '100%', borderCollapse: 'collapse' }}>
            <thead>
              <tr style={{ borderBottom: '1px solid var(--border)' }}>
                {['Campaign', 'Cluster', 'Channel', 'Sent', 'Delivered', 'Opened', 'Clicked', 'CTR', 'Status'].map(h => (
                  <th key={h} style={{ padding: '8px 12px', textAlign: 'left', fontSize: 11, color: 'var(--text-muted)', fontWeight: 600 }}>{h}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {(campaigns || []).map(c => {
                const ctr = c.total_opened > 0 ? ((c.total_clicked || 0) / c.total_opened * 100).toFixed(1) : 0
                return (
                  <tr key={c.id} style={{ borderBottom: '1px solid var(--border)' }}>
                    <td style={{ padding: '12px', fontSize: 13, fontWeight: 500 }}>{c.name}</td>
                    <td style={{ padding: '12px' }}>
                      <span style={{ fontSize: 11, padding: '3px 8px', borderRadius: 4, background: (DNA_COLORS[c.target_cluster] || '#7c6fff') + '22', color: DNA_COLORS[c.target_cluster] || '#7c6fff' }}>
                        {c.target_cluster}
                      </span>
                    </td>
                    <td style={{ padding: '12px', fontSize: 12, color: 'var(--text-secondary)', textTransform: 'capitalize' }}>{c.channel}</td>
                    <td style={{ padding: '12px', fontSize: 13 }}>{c.total_sent || 0}</td>
                    <td style={{ padding: '12px', fontSize: 13, color: 'var(--green)' }}>{c.total_delivered || 0}</td>
                    <td style={{ padding: '12px', fontSize: 13, color: 'var(--accent)' }}>{c.total_opened || 0}</td>
                    <td style={{ padding: '12px', fontSize: 13, color: 'var(--yellow)' }}>{c.total_clicked || 0}</td>
                    <td style={{ padding: '12px', fontSize: 13, fontWeight: 600 }}>{ctr}%</td>
                    <td style={{ padding: '12px' }}>
                      <span style={{ fontSize: 11, padding: '3px 8px', borderRadius: 20,
                        background: c.status === 'running' ? 'var(--green-dim)' : 'var(--bg-elevated)',
                        color: c.status === 'running' ? 'var(--green)' : 'var(--text-muted)' }}>
                        {c.status}
                      </span>
                    </td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        ) : (
          <EmptyState message="No campaigns yet. Go to AI Strategist to launch one." />
        )}
      </div>
    </div>
  )
}

function EmptyState({ message }) {
  return (
    <div style={{ padding: '40px 20px', textAlign: 'center', color: 'var(--text-muted)', fontSize: 13 }}>
      {message}
    </div>
  )
}
