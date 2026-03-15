import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { Alert, AlertRule, AlertStats } from '@/types'
import * as alertsApi from '@/api/alerts'

export const useAlertsStore = defineStore('alerts', () => {
  const alerts = ref<Alert[]>([])
  const activeAlerts = ref<Alert[]>([])
  const rules = ref<AlertRule[]>([])
  const stats = ref<AlertStats | null>(null)
  const loading = ref(false)
  const totalAlerts = ref(0)

  async function fetchAlerts(page = 1, severity?: string, status?: string) {
    loading.value = true
    try {
      const response = await alertsApi.getAlerts(page, 50, severity, status)
      alerts.value = response.items
      totalAlerts.value = response.total
    } finally {
      loading.value = false
    }
  }

  async function fetchActiveAlerts() {
    try {
      activeAlerts.value = await alertsApi.getActiveAlerts()
    } catch {
      activeAlerts.value = []
    }
  }

  async function fetchRules() {
    loading.value = true
    try {
      rules.value = await alertsApi.getRules()
    } finally {
      loading.value = false
    }
  }

  async function fetchStats() {
    try {
      stats.value = await alertsApi.getAlertStats()
    } catch {
      stats.value = null
    }
  }

  async function acknowledge(id: string) {
    const updated = await alertsApi.acknowledgeAlert(id)
    const idx = alerts.value.findIndex(a => a.id === id)
    if (idx !== -1) alerts.value[idx] = updated
    activeAlerts.value = activeAlerts.value.filter(a => a.id !== id || updated.status === 'firing')
  }

  async function resolve(id: string) {
    const updated = await alertsApi.resolveAlert(id)
    const idx = alerts.value.findIndex(a => a.id === id)
    if (idx !== -1) alerts.value[idx] = updated
    activeAlerts.value = activeAlerts.value.filter(a => a.id !== id)
  }

  async function createRule(data: Omit<AlertRule, 'id' | 'created_at' | 'updated_at'>) {
    const rule = await alertsApi.createRule(data)
    rules.value.push(rule)
    return rule
  }

  async function updateRule(id: string, data: Partial<AlertRule>) {
    const updated = await alertsApi.updateRule(id, data)
    const idx = rules.value.findIndex(r => r.id === id)
    if (idx !== -1) rules.value[idx] = updated
    return updated
  }

  async function deleteRule(id: string) {
    await alertsApi.deleteRule(id)
    rules.value = rules.value.filter(r => r.id !== id)
  }

  async function toggleRule(id: string, enabled: boolean) {
    const updated = await alertsApi.toggleRule(id, enabled)
    const idx = rules.value.findIndex(r => r.id === id)
    if (idx !== -1) rules.value[idx] = updated
  }

  return {
    alerts,
    activeAlerts,
    rules,
    stats,
    loading,
    totalAlerts,
    fetchAlerts,
    fetchActiveAlerts,
    fetchRules,
    fetchStats,
    acknowledge,
    resolve,
    createRule,
    updateRule,
    deleteRule,
    toggleRule
  }
})
