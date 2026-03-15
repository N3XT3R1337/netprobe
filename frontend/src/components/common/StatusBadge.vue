<script setup lang="ts">
import { computed } from 'vue'

const props = defineProps<{
  status: string
}>()

const badgeClass = computed(() => {
  const s = props.status.toLowerCase()
  if (s === 'up' || s === 'success' || s === 'resolved' || s === 'open') return 'badge-up'
  if (s === 'down' || s === 'critical' || s === 'failure' || s === 'firing') return 'badge-down'
  if (s === 'warning' || s === 'acknowledged' || s === 'filtered') return 'badge-warning'
  if (s === 'info') return 'badge-info'
  return 'badge-unknown'
})
</script>

<template>
  <span class="badge" :class="badgeClass">{{ status }}</span>
</template>

<style scoped>
.badge {
  display: inline-flex;
  align-items: center;
  padding: 2px 8px;
  font-size: 11px;
  font-weight: 600;
  border-radius: 10px;
  text-transform: uppercase;
  letter-spacing: 0.3px;
}

.badge-up {
  background: rgba(63, 185, 80, 0.15);
  color: var(--accent-green);
}

.badge-down {
  background: rgba(248, 81, 73, 0.15);
  color: var(--accent-red);
}

.badge-warning {
  background: rgba(210, 153, 34, 0.15);
  color: var(--accent-yellow);
}

.badge-info {
  background: rgba(88, 166, 255, 0.15);
  color: var(--accent-blue);
}

.badge-unknown {
  background: rgba(139, 148, 158, 0.15);
  color: var(--text-secondary);
}
</style>
