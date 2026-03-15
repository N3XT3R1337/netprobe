import client from './client'
import type { DashboardSummary, HealthEntry, RecentEvent, TopIssue, MetricPoint, UptimeEntry } from '@/types'

export async function getSummary(): Promise<DashboardSummary> {
  const response = await client.get('/dashboard/summary')
  return response.data
}

export async function getHealth(): Promise<HealthEntry[]> {
  const response = await client.get('/dashboard/health')
  return response.data
}

export async function getRecentEvents(limit = 20): Promise<RecentEvent[]> {
  const response = await client.get('/dashboard/events', { params: { limit } })
  return response.data
}

export async function getTopIssues(limit = 10): Promise<TopIssue[]> {
  const response = await client.get('/dashboard/issues', { params: { limit } })
  return response.data
}

export async function getMetrics(metric: string, hours = 24): Promise<MetricPoint[]> {
  const response = await client.get('/dashboard/metrics', { params: { metric, hours } })
  return response.data
}

export async function getUptime(): Promise<UptimeEntry[]> {
  const response = await client.get('/dashboard/uptime')
  return response.data
}
