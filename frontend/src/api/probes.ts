import client from './client'
import type { ProbeResult, ProbeRequest, PaginatedResponse, ProbeStats } from '@/types'

export async function getProbes(page = 1, pageSize = 50, type?: string): Promise<PaginatedResponse<ProbeResult>> {
  const response = await client.get('/probes', { params: { page, page_size: pageSize, type } })
  return response.data
}

export async function runPing(target: string, count = 4): Promise<ProbeResult> {
  const response = await client.post('/probes/ping', { target, count })
  return response.data
}

export async function runHTTP(target: string, method = 'GET', path = '/'): Promise<ProbeResult> {
  const response = await client.post('/probes/http', { target, method, path })
  return response.data
}

export async function runTCP(target: string, port: number, timeout = 5000): Promise<ProbeResult> {
  const response = await client.post('/probes/tcp', { target, port, timeout_ms: timeout })
  return response.data
}

export async function runDNS(target: string, recordType = 'A'): Promise<ProbeResult> {
  const response = await client.post('/probes/dns', { target, record_type: recordType })
  return response.data
}

export async function getHostProbes(hostId: string, page = 1): Promise<PaginatedResponse<ProbeResult>> {
  const response = await client.get(`/probes/host/${hostId}`, { params: { page } })
  return response.data
}

export async function getProbeStats(): Promise<ProbeStats> {
  const response = await client.get('/probes/stats')
  return response.data
}

export async function runBulkProbes(requests: ProbeRequest[]): Promise<ProbeResult[]> {
  const response = await client.post('/probes/bulk', { requests })
  return response.data
}
