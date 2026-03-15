<script setup lang="ts">
import { computed } from 'vue'
import type { LatencyPercentiles } from '@/types'

const props = defineProps<{
  percentiles: LatencyPercentiles | null
}>()

const items = computed(() => {
  if (!props.percentiles) return []
  const p = props.percentiles
  const maxVal = Math.max(p.p50, p.p75, p.p90, p.p95, p.p99, 1)
  return [
    { label: 'p50', value: p.p50, pct: (p.p50 / maxVal) * 100, color: 'var(--accent-green)' },
    { label: 'p75', value: p.p75, pct: (p.p75 / maxVal) * 100, color: 'var(--accent-blue)' },
    { label: 'p90', value: p.p90, pct: (p.p90 / maxVal) * 100, color: 'var(--accent-yellow)' },
    { label: 'p95', value: p.p95, pct: (p.p95 / maxVal) * 100, color: 'var(--accent-orange)' },
    { label: 'p99', value: p.p99, pct: (p.p99 / maxVal) * 100, color: 'var(--accent-red)' }
  ]
})
</script>

<template>
  <div class="percentile-display card">
    <h3 class="section-title">Latency Percentiles</h3>
    <div v-if="percentiles" class="percentile-bars">
      <div v-for="item in items" :key="item.label" class="percentile-item">
        <span class="percentile-label">{{ item.label }}</span>
        <div class="bar-wrapper">
          <div class="bar-fill" :style="{ width: `${item.pct}%`, backgroundColor: item.color }"></div>
        </div>
        <span class="percentile-value">{{ item.value.toFixed(1) }}ms</span>
      </div>
    </div>
    <div v-else class="empty-state-text">No percentile data available</div>
  </div>
</template>

<style scoped>
.percentile-bars {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.percentile-item {
  display: grid;
  grid-template-columns: 40px 1fr 70px;
  align-items: center;
  gap: 12px;
}

.percentile-label {
  font-size: 13px;
  font-weight: 600;
  color: var(--text-secondary);
  font-family: var(--font-mono);
}

.bar-wrapper {
  height: 20px;
  background: var(--bg-primary);
  border-radius: 4px;
  overflow: hidden;
}

.bar-fill {
  height: 100%;
  border-radius: 4px;
  transition: width 0.5s ease;
  min-width: 4px;
}

.percentile-value {
  font-size: 13px;
  font-weight: 600;
  color: var(--text-primary);
  text-align: right;
  font-family: var(--font-mono);
}

.empty-state-text {
  color: var(--text-muted);
  text-align: center;
  padding: 24px;
}
</style>
