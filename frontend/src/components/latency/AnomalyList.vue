<script setup lang="ts">
import type { LatencyAnomaly } from '@/types'
import { format } from 'date-fns'

defineProps<{
  anomalies: LatencyAnomaly[]
}>()

function formatDate(ts: string): string {
  return format(new Date(ts), 'MMM d, HH:mm:ss')
}
</script>

<template>
  <div class="anomaly-list card">
    <h3 class="section-title">Latency Anomalies</h3>
    <div v-if="anomalies.length > 0" class="anomalies">
      <div v-for="anomaly in anomalies" :key="anomaly.id" class="anomaly-item">
        <div class="anomaly-indicator"></div>
        <div class="anomaly-body">
          <div class="anomaly-value">
            {{ anomaly.value_ms.toFixed(1) }}ms
            <span class="anomaly-deviation">({{ anomaly.deviation > 0 ? '+' : '' }}{{ anomaly.deviation.toFixed(1) }}x deviation)</span>
          </div>
          <div class="anomaly-range">
            Expected: {{ anomaly.expected_min.toFixed(1) }}ms - {{ anomaly.expected_max.toFixed(1) }}ms
          </div>
        </div>
        <div class="anomaly-time">{{ formatDate(anomaly.timestamp) }}</div>
      </div>
    </div>
    <div v-else class="empty-anomalies">No anomalies detected</div>
  </div>
</template>

<style scoped>
.anomalies {
  display: flex;
  flex-direction: column;
  gap: 8px;
  max-height: 320px;
  overflow-y: auto;
}

.anomaly-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px;
  background: var(--bg-primary);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-md);
}

.anomaly-indicator {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--accent-red);
  flex-shrink: 0;
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.4; }
}

.anomaly-body {
  flex: 1;
}

.anomaly-value {
  font-size: 14px;
  font-weight: 600;
  color: var(--accent-red);
}

.anomaly-deviation {
  font-weight: 400;
  font-size: 12px;
  color: var(--text-muted);
}

.anomaly-range {
  font-size: 12px;
  color: var(--text-secondary);
  margin-top: 2px;
}

.anomaly-time {
  font-size: 11px;
  color: var(--text-muted);
  white-space: nowrap;
}

.empty-anomalies {
  color: var(--text-muted);
  text-align: center;
  padding: 24px;
}
</style>
