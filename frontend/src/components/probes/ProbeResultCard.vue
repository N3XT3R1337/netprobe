<script setup lang="ts">
import StatusBadge from '@/components/common/StatusBadge.vue'
import type { ProbeResult } from '@/types'
import { format } from 'date-fns'

defineProps<{
  result: ProbeResult
}>()

function formatDate(ts: string): string {
  return format(new Date(ts), 'MMM d, HH:mm:ss')
}
</script>

<template>
  <div class="probe-result-card">
    <div class="result-header">
      <span class="result-type">{{ result.type.toUpperCase() }}</span>
      <StatusBadge :status="result.status" />
    </div>
    <div class="result-target mono">{{ result.target }}</div>
    <div class="result-metrics">
      <div class="metric">
        <span class="metric-label">Latency</span>
        <span class="metric-val">{{ result.latency_ms.toFixed(1) }} ms</span>
      </div>
      <div v-if="result.details.status_code" class="metric">
        <span class="metric-label">Status Code</span>
        <span class="metric-val">{{ result.details.status_code }}</span>
      </div>
      <div v-if="result.details.body_size" class="metric">
        <span class="metric-label">Body Size</span>
        <span class="metric-val">{{ result.details.body_size }} B</span>
      </div>
    </div>
    <div v-if="result.details.error" class="result-error">{{ result.details.error }}</div>
    <div class="result-time">{{ formatDate(result.timestamp) }}</div>
  </div>
</template>

<style scoped>
.probe-result-card {
  background: var(--bg-secondary);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-lg);
  padding: 16px;
}

.result-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 8px;
}

.result-type {
  font-size: 12px;
  font-weight: 700;
  color: var(--accent-blue);
  background: rgba(88, 166, 255, 0.1);
  padding: 2px 8px;
  border-radius: 4px;
}

.result-target {
  font-size: 14px;
  color: var(--text-primary);
  margin-bottom: 12px;
}

.result-metrics {
  display: flex;
  gap: 20px;
  margin-bottom: 8px;
}

.metric {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.metric-label {
  font-size: 11px;
  color: var(--text-muted);
  text-transform: uppercase;
}

.metric-val {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
}

.result-error {
  color: var(--accent-red);
  font-size: 13px;
  margin-top: 8px;
  padding: 8px;
  background: rgba(248, 81, 73, 0.1);
  border-radius: var(--radius-sm);
}

.result-time {
  font-size: 11px;
  color: var(--text-muted);
  margin-top: 8px;
}
</style>
