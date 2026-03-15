import client from './client'
import type { LatencyRecord, LatencyPercentiles, LatencyAnomaly, LatencyStats, MetricPoint } from '@/types'

export async function getLatency(hours = 24): Promise<LatencyRecord[]> {
  const response = await client.get('/latency', { params: { hours } })
  return response.data
}

export async function getHostLatency(hostId: string, hours = 24): Promise<LatencyRecord[]> {
  const response = await client.get(`/latency/host/${hostId}`, { params: { hours } })
  return response.data
}

export async function getLatencyTrend(hostId: string, hours = 24): Promise<MetricPoint[]> {
  const response = await client.get(`/latency/host/${hostId}/trend`, { params: { hours } })
  return response.data
}

export async function getPercentiles(hostId: string, hours = 24): Promise<LatencyPercentiles> {
  const response = await client.get(`/latency/host/${hostId}/percentiles`, { params: { hours } })
  return response.data
}

export async function getAnomalies(hostId: string, hours = 24): Promise<LatencyAnomaly[]> {
  const response = await client.get(`/latency/host/${hostId}/anomalies`, { params: { hours } })
  return response.data
}

export async function getJitter(hostId: string, hours = 24): Promise<MetricPoint[]> {
  const response = await client.get(`/latency/host/${hostId}/jitter`, { params: { hours } })
  return response.data
}

export async function getPacketLoss(hostId: string, hours = 24): Promise<MetricPoint[]> {
  const response = await client.get(`/latency/host/${hostId}/packet-loss`, { params: { hours } })
  return response.data
}

export async function getLatencyStats(hostId: string): Promise<LatencyStats> {
  const response = await client.get(`/latency/host/${hostId}/stats`)
  return response.data
}
