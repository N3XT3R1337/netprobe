<script setup lang="ts">
import { ref, computed } from 'vue'
import StatusBadge from '@/components/common/StatusBadge.vue'
import type { ProbeResult } from '@/types'
import { format } from 'date-fns'

const props = defineProps<{
  probes: ProbeResult[]
}>()

const typeFilter = ref('all')

const filteredProbes = computed(() => {
  if (typeFilter.value === 'all') return props.probes
  return props.probes.filter(p => p.type === typeFilter.value)
})

function formatDate(ts: string): string {
  return format(new Date(ts), 'MMM d, HH:mm:ss')
}
</script>

<template>
  <div class="probe-list">
    <div class="list-controls">
      <select v-model="typeFilter" style="width: 160px;">
        <option value="all">All Types</option>
        <option value="ping">Ping</option>
        <option value="http">HTTP</option>
        <option value="tcp">TCP</option>
        <option value="dns">DNS</option>
      </select>
    </div>
    <div class="table-responsive">
      <table>
        <thead>
          <tr>
            <th>Type</th>
            <th>Target</th>
            <th>Status</th>
            <th>Latency</th>
            <th>Timestamp</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="probe in filteredProbes" :key="probe.id">
            <td><span class="probe-type-badge">{{ probe.type.toUpperCase() }}</span></td>
            <td class="mono">{{ probe.target }}</td>
            <td><StatusBadge :status="probe.status" /></td>
            <td>{{ probe.latency_ms.toFixed(1) }} ms</td>
            <td>{{ formatDate(probe.timestamp) }}</td>
          </tr>
          <tr v-if="filteredProbes.length === 0">
            <td colspan="5" style="text-align: center; color: var(--text-muted); padding: 32px;">No probes found</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<style scoped>
.list-controls {
  margin-bottom: 12px;
}

.probe-type-badge {
  font-size: 11px;
  font-weight: 600;
  padding: 2px 8px;
  border-radius: 4px;
  background: var(--bg-tertiary);
  color: var(--accent-blue);
}
</style>
