const API_BASE = (import.meta.env.VITE_API_BASE || '').replace(/\/$/, '')

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, options)
  const data = await response.json()
  if (!response.ok) {
    throw new Error(typeof data.detail === 'string' ? data.detail : JSON.stringify(data.detail))
  }
  return data
}

export function fetchDemoData() {
  return request('/api/demo-data')
}

export function uploadCsv(file) {
  const formData = new FormData()
  formData.append('file', file)
  return request('/api/upload-csv', {
    method: 'POST',
    body: formData
  })
}

export function trainModel() {
  return request('/api/train-model', { method: 'POST' })
}

export function fetchCharts() {
  return request('/api/charts')
}

export function fetchRiskResults() {
  return request('/api/risk-results')
}

export function generatePlan(task) {
  return request('/api/generate-plan', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(task)
  })
}

export function generateAdvice(task) {
  return request('/api/generate-advice', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(task)
  })
}
