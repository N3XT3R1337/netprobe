<script setup lang="ts">
import { computed } from 'vue'

const props = defineProps<{
  label: string
  value: string | number
  previousValue?: number
  unit?: string
  color?: string
}>()

const trend = computed(() => {
  if (props.previousValue === undefined || typeof props.value !== 'number') return null
  const diff = props.value - props.previousValue
  if (diff > 0) return { direction: 'up' as const, value: diff }
  if (diff < 0) return { direction: 'down' as const, value: Math.abs(diff) }
  return { direction: 'flat' as const, value: 0 }
})

const trendClass = computed(() => {
  if (!trend.value) return ''
  if (trend.value.direction === 'up') return 'trend-up'
  if (trend.value.direction === 'down') return 'trend-down'
  return 'trend-flat'
})
</script>

<template>
  <div class="metric-card">
    <div class="metric-label">{{ label }}</div>
    <div class="metric-value" :style="color ? { color } : {}">
      {{ value }}
      <span v-if="unit" class="metric-unit">{{ unit }}</span>
    </div>
    <div v-if="trend" class="metric-trend" :class="trendClass">
      <span v-if="trend.direction === 'up'">&#9650;</span>
      <span v-else-if="trend.direction === 'down'">&#9660;</span>
      <span v-else>&#9654;</span>
      {{ trend.value.toFixed(1) }}
    </div>
  </div>
</template>

<style scoped>
.metric-card {
  background: var(--bg-secondary);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-lg);
  padding: 20px;
  transition: box-shadow var(--transition-normal);
}

.metric-card:hover {
  box-shadow: var(--card-shadow-hover);
}

.metric-label {
  font-size: 12px;
  font-weight: 500;
  color: var(--text-muted);
  text-transform: uppercase;
  letter-spacing: 0.5px;
  margin-bottom: 8px;
}

.metric-value {
  font-size: 28px;
  font-weight: 700;
  color: var(--text-primary);
  line-height: 1.2;
}

.metric-unit {
  font-size: 14px;
  font-weight: 400;
  color: var(--text-secondary);
}

.metric-trend {
  font-size: 12px;
  margin-top: 6px;
  font-weight: 500;
}

.trend-up {
  color: var(--accent-green);
}

.trend-down {
  color: var(--accent-red);
}

.trend-flat {
  color: var(--text-muted);
}
</style>
