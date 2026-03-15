import client from './client'
import type { SSLCertificate, SSLStats } from '@/types'

export async function getSSLCerts(): Promise<SSLCertificate[]> {
  const response = await client.get('/ssl')
  return response.data
}

export async function checkSSL(hostname: string, port = 443): Promise<SSLCertificate> {
  const response = await client.post('/ssl/check', { hostname, port })
  return response.data
}

export async function getExpiring(days = 30): Promise<SSLCertificate[]> {
  const response = await client.get('/ssl/expiring', { params: { days } })
  return response.data
}

export async function getSSLStats(): Promise<SSLStats> {
  const response = await client.get('/ssl/stats')
  return response.data
}

export async function checkAll(): Promise<{ checked: number; errors: number }> {
  const response = await client.post('/ssl/check-all')
  return response.data
}

export async function getSSLCalendar(): Promise<Array<{ date: string; certs: SSLCertificate[] }>> {
  const response = await client.get('/ssl/calendar')
  return response.data
}
