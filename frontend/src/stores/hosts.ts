import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { Host, HostStats } from '@/types'
import * as hostsApi from '@/api/hosts'

export const useHostsStore = defineStore('hosts', () => {
  const hosts = ref<Host[]>([])
  const selectedHost = ref<Host | null>(null)
  const stats = ref<HostStats | null>(null)
  const loading = ref(false)
  const totalHosts = ref(0)

  async function fetchHosts(page = 1, pageSize = 50) {
    loading.value = true
    try {
      const response = await hostsApi.getHosts(page, pageSize)
      hosts.value = response.items
      totalHosts.value = response.total
    } finally {
      loading.value = false
    }
  }

  async function fetchHost(id: string) {
    loading.value = true
    try {
      selectedHost.value = await hostsApi.getHost(id)
    } finally {
      loading.value = false
    }
  }

  async function fetchStats() {
    try {
      stats.value = await hostsApi.getHostStats()
    } catch {
      stats.value = null
    }
  }

  async function createHost(data: { ip: string; hostname: string; notes: string }) {
    const host = await hostsApi.createHost(data)
    hosts.value.push(host)
    return host
  }

  async function updateHost(id: string, data: Partial<Host>) {
    const updated = await hostsApi.updateHost(id, data)
    const idx = hosts.value.findIndex(h => h.id === id)
    if (idx !== -1) hosts.value[idx] = updated
    if (selectedHost.value?.id === id) selectedHost.value = updated
    return updated
  }

  async function deleteHost(id: string) {
    await hostsApi.deleteHost(id)
    hosts.value = hosts.value.filter(h => h.id !== id)
    if (selectedHost.value?.id === id) selectedHost.value = null
  }

  async function searchHosts(query: string) {
    if (!query.trim()) {
      await fetchHosts()
      return
    }
    loading.value = true
    try {
      hosts.value = await hostsApi.searchHosts(query)
    } finally {
      loading.value = false
    }
  }

  return {
    hosts,
    selectedHost,
    stats,
    loading,
    totalHosts,
    fetchHosts,
    fetchHost,
    fetchStats,
    createHost,
    updateHost,
    deleteHost,
    searchHosts
  }
})
