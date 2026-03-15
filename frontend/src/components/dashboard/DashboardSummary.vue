<script setup lang="ts">
import MetricCard from '@/components/common/MetricCard.vue'
import type { DashboardSummary } from '@/types'

defineProps<{
  summary: DashboardSummary | null
}>()
</script>

<template>
  <div class="summary-grid" v-if="summary">
    <MetricCard
      label="Total Hosts"
      :value="summary.total_hosts"
      color="var(--accent-blue)"
    />
    <MetricCard
      label="Hosts Up"
      :value="summary.hosts_up"
      color="var(--accent-green)"
    />
    <MetricCard
      label="Active Alerts"
      :value="summary.active_alerts"
      :color="summary.active_alerts > 0 ? 'var(--accent-red)' : 'var(--accent-green)'"
    />
    <MetricCard
      label="Avg Latency"
      :value="summary.avg_latency_ms.toFixed(1)"
      unit="ms"
      color="var(--accent-purple)"
    />
    <MetricCard
      label="Uptime"
      :value="summary.uptime_percent.toFixed(1)"
      unit="%"
      color="var(--accent-green)"
    />
    <MetricCard
      label="Critical Alerts"
      :value="summary.critical_alerts"
      :color="summary.critical_alerts > 0 ? 'var(--accent-red)' : 'var(--text-muted)'"
    />
    <MetricCard
      label="Hosts Down"
      :value="summary.hosts_down"
      :color="summary.hosts_down > 0 ? 'var(--accent-red)' : 'var(--accent-green)'"
    />
    <MetricCard
      label="Probes Today"
      :value="summary.total_probes_today"
      color="var(--accent-blue)"
    />
  </div>
</template>

<style scoped>
.summary-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
}

@media (max-width: 1200px) {
  .summary-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 600px) {
  .summary-grid {
    grid-template-columns: 1fr;
  }
}
</style>
