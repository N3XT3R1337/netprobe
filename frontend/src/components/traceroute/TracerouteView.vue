<script setup lang="ts">
import type { TracerouteResult } from '@/types'

defineProps<{
  result: TracerouteResult | null
}>()

function getRttColor(rtt: number | null): string {
  if (rtt === null) return 'var(--text-muted)'
  if (rtt < 10) return 'var(--accent-green)'
  if (rtt < 50) return 'var(--accent-blue)'
  if (rtt < 100) return 'var(--accent-yellow)'
  return 'var(--accent-red)'
}

function getAvgRtt(hop: { rtt1_ms: number | null; rtt2_ms: number | null; rtt3_ms: number | null }): number | null {
  const vals = [hop.rtt1_ms, hop.rtt2_ms, hop.rtt3_ms].filter((v): v is number => v !== null)
  if (vals.length === 0) return null
  return vals.reduce((a, b) => a + b, 0) / vals.length
}
</script>

<template>
  <div class="traceroute-visual card" v-if="result">
    <h3 class="section-title">Traceroute to {{ result.target }}</h3>
    <div class="hop-path">
      <div v-for="hop in result.hops" :key="hop.hop" class="hop-node-wrapper">
        <div class="hop-connector" v-if="hop.hop > 1"></div>
        <div class="hop-node" :style="{ borderColor: getRttColor(getAvgRtt(hop)) }">
          <div class="hop-number">{{ hop.hop }}</div>
          <div class="hop-ip mono">{{ hop.ip || '*' }}</div>
          <div class="hop-hostname" v-if="hop.hostname && hop.hostname !== hop.ip">{{ hop.hostname }}</div>
          <div class="hop-rtt" :style="{ color: getRttColor(getAvgRtt(hop)) }">
            {{ getAvgRtt(hop) !== null ? `${getAvgRtt(hop)!.toFixed(1)}ms` : 'timeout' }}
          </div>
        </div>
      </div>
    </div>
    <div class="traceroute-meta">
      <span>Total hops: {{ result.total_hops }}</span>
      <span>Status: {{ result.completed ? 'Complete' : 'Incomplete' }}</span>
    </div>
  </div>
  <div v-else class="card" style="text-align: center; padding: 48px; color: var(--text-muted);">
    Run a traceroute to see results
  </div>
</template>

<style scoped>
.hop-path {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
  align-items: center;
  padding: 16px 0;
}

.hop-node-wrapper {
  display: flex;
  align-items: center;
}

.hop-connector {
  width: 24px;
  height: 2px;
  background: var(--border-color);
}

.hop-node {
  background: var(--bg-primary);
  border: 2px solid var(--border-color);
  border-radius: var(--radius-lg);
  padding: 10px 14px;
  min-width: 100px;
  text-align: center;
  transition: transform 0.15s ease;
}

.hop-node:hover {
  transform: scale(1.05);
}

.hop-number {
  font-size: 10px;
  color: var(--text-muted);
  margin-bottom: 2px;
}

.hop-ip {
  font-size: 12px;
  color: var(--text-primary);
  font-weight: 600;
}

.hop-hostname {
  font-size: 10px;
  color: var(--text-secondary);
  max-width: 120px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.hop-rtt {
  font-size: 12px;
  font-weight: 600;
  margin-top: 4px;
}

.traceroute-meta {
  display: flex;
  gap: 20px;
  font-size: 13px;
  color: var(--text-secondary);
  padding-top: 12px;
  border-top: 1px solid var(--border-color);
}
</style>
