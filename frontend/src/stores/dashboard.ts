import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { DashboardSummary, HealthEntry, RecentEvent, TopIssue, UptimeEntry, MetricPoint } from '@/types'
import * as dashboardApi from '@/api/dashboard'

export const useDashboardStore = defineStore('dashboard', () => {
  const summary = ref<DashboardSummary | null>(null)
  const health = ref<HealthEntry[]>([])
  const recentEvents = ref<RecentEvent[]>([])
  const topIssues = ref<TopIssue[]>([])
  const uptime = ref<UptimeEntry[]>([])
  const metrics = ref<MetricPoint[]>([])
  const loading = ref(false)
  let refreshInterval: ReturnType<typeof setInterval> | null = null

  async function fetchSummary() {
    try {
      summary.value = await dashboardApi.getSummary()
    } catch {
      summary.value = null
    }
  }

  async function fetchHealth() {
    try {
      health.value = await dashboardApi.getHealth()
    } catch {
      health.value = []
    }
  }

  async function fetchRecentEvents() {
    try {
      recentEvents.value = await dashboardApi.getRecentEvents()
    } catch {
      recentEvents.value = []
    }
  }

  async function fetchTopIssues() {
    try {
      topIssues.value = await dashboardApi.getTopIssues()
    } catch {
      topIssues.value = []
    }
  }

  async function fetchUptime() {
    try {
      uptime.value = await dashboardApi.getUptime()
    } catch {
      uptime.value = []
    }
  }

  async function fetchMetrics(metric: string, hours = 24) {
    try {
      metrics.value = await dashboardApi.getMetrics(metric, hours)
    } catch {
      metrics.value = []
    }
  }

  async function fetchAll() {
    loading.value = true
    try {
      await Promise.all([
        fetchSummary(),
        fetchHealth(),
        fetchRecentEvents(),
        fetchTopIssues(),
        fetchUptime()
      ])
    } finally {
      loading.value = false
    }
  }

  function startAutoRefresh(intervalMs = 30000) {
    stopAutoRefresh()
    refreshInterval = setInterval(fetchAll, intervalMs)
  }

  function stopAutoRefresh() {
    if (refreshInterval) {
      clearInterval(refreshInterval)
      refreshInterval = null
    }
  }

  return {
    summary,
    health,
    recentEvents,
    topIssues,
    uptime,
    metrics,
    loading,
    fetchSummary,
    fetchHealth,
    fetchRecentEvents,
    fetchTopIssues,
    fetchUptime,
    fetchMetrics,
    fetchAll,
    startAutoRefresh,
    stopAutoRefresh
  }
})
