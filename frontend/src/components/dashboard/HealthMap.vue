<script setup lang="ts">
import { useRouter } from 'vue-router'
import type { HealthEntry } from '@/types'

defineProps<{
  entries: HealthEntry[]
}>()

const router = useRouter()

function getColor(status: string): string {
  if (status === 'up') return 'var(--accent-green)'
  if (status === 'down') return 'var(--accent-red)'
  return 'var(--accent-yellow)'
}

function navigateToHost(hostId: string) {
  router.push(`/hosts/${hostId}`)
}
</script>

<template>
  <div class="health-map-card">
    <h3 class="section-title">Host Health Map</h3>
    <div class="health-grid">
      <div
        v-for="entry in entries"
        :key="entry.host_id"
        class="health-cell"
        :style="{ backgroundColor: getColor(entry.status) }"
        :title="`${entry.hostname || entry.ip} - ${entry.status} (${entry.latency_ms.toFixed(1)}ms)`"
        @click="navigateToHost(entry.host_id)"
      ></div>
    </div>
    <div v-if="entries.length === 0" class="empty-map">No hosts to display</div>
    <div class="health-legend">
      <span class="legend-item"><span class="legend-dot" style="background: var(--accent-green)"></span>Up</span>
      <span class="legend-item"><span class="legend-dot" style="background: var(--accent-yellow)"></span>Warning</span>
      <span class="legend-item"><span class="legend-dot" style="background: var(--accent-red)"></span>Down</span>
    </div>
  </div>
</template>

<style scoped>
.health-map-card {
  background: var(--bg-secondary);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-lg);
  padding: 20px;
}

.health-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(24px, 1fr));
  gap: 4px;
  margin-bottom: 12px;
}

.health-cell {
  width: 24px;
  height: 24px;
  border-radius: 4px;
  cursor: pointer;
  transition: transform 0.1s ease, opacity 0.1s ease;
  opacity: 0.85;
}

.health-cell:hover {
  transform: scale(1.3);
  opacity: 1;
  z-index: 1;
}

.empty-map {
  color: var(--text-muted);
  text-align: center;
  padding: 32px;
  font-size: 14px;
}

.health-legend {
  display: flex;
  gap: 16px;
  font-size: 12px;
  color: var(--text-secondary);
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 4px;
}

.legend-dot {
  width: 10px;
  height: 10px;
  border-radius: 2px;
  display: inline-block;
}
</style>
