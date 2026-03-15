import client from './client'
import type { TopologyData, TopologyNode, TopologyStats } from '@/types'

export async function getTopology(): Promise<TopologyData> {
  const response = await client.get('/topology')
  return response.data
}

export async function getNodes(): Promise<TopologyNode[]> {
  const response = await client.get('/topology/nodes')
  return response.data
}

export async function updateNode(id: string, data: Partial<TopologyNode>): Promise<TopologyNode> {
  const response = await client.put(`/topology/nodes/${id}`, data)
  return response.data
}

export async function discoverTopology(): Promise<TopologyData> {
  const response = await client.post('/topology/discover')
  return response.data
}

export async function getTopologyStats(): Promise<TopologyStats> {
  const response = await client.get('/topology/stats')
  return response.data
}
