import client from './client'
import type { Alert, AlertRule, AlertStats, PaginatedResponse, Incident } from '@/types'

export async function getAlerts(page = 1, pageSize = 50, severity?: string, status?: string): Promise<PaginatedResponse<Alert>> {
  const response = await client.get('/alerts', { params: { page, page_size: pageSize, severity, status } })
  return response.data
}

export async function getAlert(id: string): Promise<Alert> {
  const response = await client.get(`/alerts/${id}`)
  return response.data
}

export async function acknowledgeAlert(id: string): Promise<Alert> {
  const response = await client.post(`/alerts/${id}/acknowledge`)
  return response.data
}

export async function resolveAlert(id: string): Promise<Alert> {
  const response = await client.post(`/alerts/${id}/resolve`)
  return response.data
}

export async function getActiveAlerts(): Promise<Alert[]> {
  const response = await client.get('/alerts/active')
  return response.data
}

export async function getAlertStats(): Promise<AlertStats> {
  const response = await client.get('/alerts/stats')
  return response.data
}

export async function getRules(): Promise<AlertRule[]> {
  const response = await client.get('/alerts/rules')
  return response.data
}

export async function createRule(data: Omit<AlertRule, 'id' | 'created_at' | 'updated_at'>): Promise<AlertRule> {
  const response = await client.post('/alerts/rules', data)
  return response.data
}

export async function updateRule(id: string, data: Partial<AlertRule>): Promise<AlertRule> {
  const response = await client.put(`/alerts/rules/${id}`, data)
  return response.data
}

export async function deleteRule(id: string): Promise<void> {
  await client.delete(`/alerts/rules/${id}`)
}

export async function toggleRule(id: string, enabled: boolean): Promise<AlertRule> {
  const response = await client.patch(`/alerts/rules/${id}/toggle`, { enabled })
  return response.data
}

export async function getIncidents(): Promise<Incident[]> {
  const response = await client.get('/alerts/incidents')
  return response.data
}
