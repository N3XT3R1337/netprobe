<script setup lang="ts">
import { ref, computed } from 'vue'
import StatusBadge from '@/components/common/StatusBadge.vue'
import type { Alert } from '@/types'
import { format } from 'date-fns'

const props = defineProps<{
  alerts: Alert[]
}>()

const emit = defineEmits<{
  acknowledge: [id: string]
  resolve: [id: string]
  select: [alert: Alert]
}>()

const severityFilter = ref('all')
const statusFilter = ref('all')

const filteredAlerts = computed(() => {
  return props.alerts.filter(a => {
    if (severityFilter.value !== 'all' && a.severity !== severityFilter.value) return false
    if (statusFilter.value !== 'all' && a.status !== statusFilter.value) return false
    return true
  })
})

function formatDate(ts: string | null): string {
  if (!ts) return '-'
  return format(new Date(ts), 'MMM d, HH:mm')
}
</script>

<template>
  <div class="alert-list">
    <div class="list-controls">
      <select v-model="severityFilter" style="width: 140px;">
        <option value="all">All Severity</option>
        <option value="critical">Critical</option>
        <option value="warning">Warning</option>
        <option value="info">Info</option>
      </select>
      <select v-model="statusFilter" style="width: 140px;">
        <option value="all">All Status</option>
        <option value="firing">Firing</option>
        <option value="acknowledged">Acknowledged</option>
        <option value="resolved">Resolved</option>
      </select>
    </div>
    <div class="table-responsive">
      <table>
        <thead>
          <tr>
            <th>Severity</th>
            <th>Status</th>
            <th>Rule</th>
            <th>Host</th>
            <th>Message</th>
            <th>Fired At</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="alert in filteredAlerts" :key="alert.id" @click="emit('select', alert)">
            <td><StatusBadge :status="alert.severity" /></td>
            <td><StatusBadge :status="alert.status" /></td>
            <td>{{ alert.rule_name }}</td>
            <td class="mono">{{ alert.host_ip }}</td>
            <td class="truncate" style="max-width: 260px;">{{ alert.message }}</td>
            <td>{{ formatDate(alert.fired_at) }}</td>
            <td @click.stop>
              <div class="action-btns">
                <button
                  v-if="alert.status === 'firing'"
                  class="btn btn-sm"
                  @click="emit('acknowledge', alert.id)"
                >
                  Ack
                </button>
                <button
                  v-if="alert.status !== 'resolved'"
                  class="btn btn-sm btn-success"
                  @click="emit('resolve', alert.id)"
                >
                  Resolve
                </button>
              </div>
            </td>
          </tr>
          <tr v-if="filteredAlerts.length === 0">
            <td colspan="7" style="text-align: center; color: var(--text-muted); padding: 32px;">No alerts found</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<style scoped>
.list-controls {
  display: flex;
  gap: 12px;
  margin-bottom: 12px;
}

.action-btns {
  display: flex;
  gap: 4px;
}

tbody tr {
  cursor: pointer;
}
</style>
