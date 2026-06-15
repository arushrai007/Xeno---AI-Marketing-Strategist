import { useQuery } from '@tanstack/react-query'
import { api } from '../services/api'

const DNA_COLORS = {
  "Premium Buyers": "#f59e0b", "Loyal Customers": "#10b981",
  "At-Risk Customers": "#ef4444", "Discount Hunters": "#8b5cf6",
  "New Customers": "#3b82f6", "Unclassified": "#555570"
}

export default function CustomersPage() {
  const { data: stats } = useQuery({ queryKey: ['customerStats'], queryFn: api.getCustomerStats })
  const { data: customers } = useQuery({ queryKey: ['customers'], queryFn: () => api.getCustomerStats() })
  const { data: allCustomers } = useQuery({
    queryKey: ['allCustomers'],
    queryFn: () => fetch(`${import.meta.env.VITE_API_URL || 'http://localhost:8000'}/api/customers?limit=50`).then(r => r.json())
  })

  return (
    <div>
      <div style={{ marginBottom: 32 }}>
        <h1 style={{ fontSize: 28, fontWeight: 700, marginBottom: 6 }}>Customers</h1>
        <p style={{ color: 'var(--text-secondary)' }}>Customer database with Shopper DNA profiles</p>
      </div>

      {/* Cluster overview */}
      {stats?.clusters?.length > 0 && (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(5, 1fr)', gap: 12, marginBottom: 32 }}>
          {stats.clusters.filter(c => c.cluster !== 'Unclassified').map(c => (
            <div key={c.cluster} className="card" style={{ textAlign: 'center', borderTop: `2px solid ${DNA_COLORS[c.cluster] || '#7c6fff'}` }}>
              <div style={{ fontSize: 28, fontWeight: 700, color: DNA_COLORS[c.cluster] || '#7c6fff' }}>{c.count}</div>
              <div style={{ fontSize: 11, color: 'var(--text-muted)', marginTop: 4 }}>{c.cluster}</div>
            </div>
          ))}
        </div>
      )}

      {/* Customer table */}
      <div className="card">
        <h3 style={{ marginBottom: 20, fontSize: 15 }}>Customer List (50 shown)</h3>
        {allCustomers?.length > 0 ? (
          <table style={{ width: '100%', borderCollapse: 'collapse' }}>
            <thead>
              <tr style={{ borderBottom: '1px solid var(--border)' }}>
                {['Name', 'Email', 'Orders', 'Total Spend', 'Last Order', 'DNA Cluster', 'Channel'].map(h => (
                  <th key={h} style={{ padding: '8px 12px', textAlign: 'left', fontSize: 11, color: 'var(--text-muted)', fontWeight: 600 }}>{h}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {allCustomers.map(c => (
                <tr key={c.id} style={{ borderBottom: '1px solid var(--border)' }}>
                  <td style={{ padding: '10px 12px', fontWeight: 500, fontSize: 13 }}>{c.name}</td>
                  <td style={{ padding: '10px 12px', fontSize: 12, color: 'var(--text-muted)' }}>{c.email}</td>
                  <td style={{ padding: '10px 12px', fontSize: 13 }}>{c.order_count}</td>
                  <td style={{ padding: '10px 12px', fontSize: 13, fontWeight: 500 }}>₹{(c.total_spend || 0).toLocaleString()}</td>
                  <td style={{ padding: '10px 12px', fontSize: 12, color: 'var(--text-muted)' }}>
                    {c.last_order_date ? new Date(c.last_order_date).toLocaleDateString('en-IN') : 'Never'}
                  </td>
                  <td style={{ padding: '10px 12px' }}>
                    <span style={{ fontSize: 11, padding: '3px 8px', borderRadius: 4,
                      background: (DNA_COLORS[c.dna_cluster] || '#555570') + '22',
                      color: DNA_COLORS[c.dna_cluster] || '#555570' }}>
                      {c.dna_cluster || 'Unclassified'}
                    </span>
                  </td>
                  <td style={{ padding: '10px 12px', fontSize: 12, color: 'var(--text-secondary)', textTransform: 'capitalize' }}>{c.preferred_channel}</td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : (
          <div style={{ padding: 40, textAlign: 'center', color: 'var(--text-muted)', fontSize: 13 }}>
            No customers yet. Go to AI Strategist and click "Load Demo Data".
          </div>
        )}
      </div>
    </div>
  )
}
