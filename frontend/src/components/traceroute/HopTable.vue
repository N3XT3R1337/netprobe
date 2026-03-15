<script setup lang="ts">
import type { TracerouteHop } from '@/types'

defineProps<{
  hops: TracerouteHop[]
}>()

function formatRtt(val: number | null): string {
  if (val === null) return '*'
  return `${val.toFixed(1)}ms`
}
</script>

<template>
  <div class="hop-table card">
    <h3 class="section-title">Hop Details</h3>
    <div class="table-responsive">
      <table>
        <thead>
          <tr>
            <th>Hop</th>
            <th>IP</th>
            <th>Hostname</th>
            <th>RTT 1</th>
            <th>RTT 2</th>
            <th>RTT 3</th>
            <th>Loss</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="hop in hops" :key="hop.hop">
            <td>{{ hop.hop }}</td>
            <td class="mono">{{ hop.ip || '*' }}</td>
            <td>{{ hop.hostname || '-' }}</td>
            <td class="mono">{{ formatRtt(hop.rtt1_ms) }}</td>
            <td class="mono">{{ formatRtt(hop.rtt2_ms) }}</td>
            <td class="mono">{{ formatRtt(hop.rtt3_ms) }}</td>
            <td>
              <span v-if="hop.loss" class="loss-indicator">LOSS</span>
              <span v-else class="no-loss">OK</span>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<style scoped>
.loss-indicator {
  font-size: 11px;
  font-weight: 600;
  color: var(--accent-red);
  background: rgba(248, 81, 73, 0.15);
  padding: 2px 6px;
  border-radius: 4px;
}

.no-loss {
  font-size: 11px;
  font-weight: 600;
  color: var(--accent-green);
}
</style>
