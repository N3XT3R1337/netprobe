import client from './client'
import type { TracerouteResult } from '@/types'

export async function runTraceroute(target: string, maxHops = 30): Promise<TracerouteResult> {
  const response = await client.post('/traceroute', { target, max_hops: maxHops })
  return response.data
}

export async function getTraceroutes(page = 1, pageSize = 20): Promise<{ items: TracerouteResult[]; total: number }> {
  const response = await client.get('/traceroute', { params: { page, page_size: pageSize } })
  return response.data
}

export async function getTraceroute(id: string): Promise<TracerouteResult> {
  const response = await client.get(`/traceroute/${id}`)
  return response.data
}

export async function getHostTraceroutes(hostId: string): Promise<TracerouteResult[]> {
  const response = await client.get(`/traceroute/host/${hostId}`)
  return response.data
}
