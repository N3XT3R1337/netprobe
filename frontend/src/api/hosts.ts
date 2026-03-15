import client from './client'
import type { Host, PaginatedResponse, HostStats } from '@/types'

export async function getHosts(page = 1, pageSize = 50): Promise<PaginatedResponse<Host>> {
  const response = await client.get('/hosts', { params: { page, page_size: pageSize } })
  return response.data
}

export async function getHost(id: string): Promise<Host> {
  const response = await client.get(`/hosts/${id}`)
  return response.data
}

export async function createHost(data: { ip: string; hostname: string; notes: string }): Promise<Host> {
  const response = await client.post('/hosts', data)
  return response.data
}

export async function updateHost(id: string, data: Partial<Host>): Promise<Host> {
  const response = await client.put(`/hosts/${id}`, data)
  return response.data
}

export async function deleteHost(id: string): Promise<void> {
  await client.delete(`/hosts/${id}`)
}

export async function scanSubnet(cidr: string): Promise<{ task_id: string }> {
  const response = await client.post('/hosts/scan-subnet', { cidr })
  return response.data
}

export async function scanPorts(hostId: string, portRange?: string): Promise<Host> {
  const response = await client.post(`/hosts/${hostId}/scan-ports`, { port_range: portRange })
  return response.data
}

export async function searchHosts(query: string): Promise<Host[]> {
  const response = await client.get('/hosts/search', { params: { q: query } })
  return response.data
}

export async function getHostStats(): Promise<HostStats> {
  const response = await client.get('/hosts/stats')
  return response.data
}
