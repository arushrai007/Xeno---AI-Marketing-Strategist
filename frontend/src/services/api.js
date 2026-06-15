const BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:800"http://34.207.234.111:8000';

export const api = {
  getCustomerStats: () => fetch(`${BASE_URL}/api/customers/stats`).then(r => r.json()),
  getCampaigns: () => fetch(`${BASE_URL}/api/campaigns`).then(r => r.json()),
  getCampaignStats: (id) => fetch(`${BASE_URL}/api/campaigns/${id}/stats`).then(r => r.json()),
  getOverview: () => fetch(`${BASE_URL}/api/analytics/overview`).then(r => r.json()),
  seedCustomers: (count = 200) => fetch(`${BASE_URL}/api/seed/customers?count=${count}`, { method: 'POST' }).then(r => r.json()),
  startAgentRun: (goal, brandName = 'PureGlow Beauty') => fetch(`${BASE_URL}/api/agent/run`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ goal, brand_name: brandName })
  }),
  getAgentRuns: () => fetch(`${BASE_URL}/api/agent/runs`).then(r => r.json()),
}

export const BASE_URL_EXPORT = BASE_URL
