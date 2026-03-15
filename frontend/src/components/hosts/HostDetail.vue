<script setup lang="ts">
import { ref, onMounted } from 'vue'
import StatusBadge from '@/components/common/StatusBadge.vue'
import BaseCard from '@/components/common/BaseCard.vue'
import PortTable from './PortTable.vue'
import ServiceList from './ServiceList.vue'
import type { Host, ProbeResult, LatencyRecord } from '@/types'
import { getHostProbes } from '@/api/probes'
import { getHostLatency } from '@/api/latency'
import { format } from 'date-fns'

const props = defineProps<{
  host: Host
}>()

const probes = ref<ProbeResult[]>([])
const latencyRecords = ref<LatencyRecord[]>([])

onMounted(async () => {
  try {
    const probeRes = await getHostProbes(props.host.id)
    probes.value = probeRes.items
  } catch {
    probes.value = []
  }
  try {
    latencyRecords.value = await getHostLatency(props.host.id)
  } catch {
    latencyRecords.value = []
  }
})

function formatDate(ts: string): string {
  if (!ts) return 'N/A'
  return format(new Date(ts), 'MMM d, yyyy HH:mm:ss')
}
</script>

<template>
  <div class="host-detail">
    <BaseCard title="Host Information">
      <div class="info-grid">
        <div class="info-item">
          <span class="info-label">IP Address</span>
          <span class="info-value mono">{{ host.ip }}</span>
        </div>
        <div class="info-item">
          <span class="info-label">Hostname</span>
          <span class="info-value">{{ host.hostname || 'N/A' }}</span>
        </div>
        <div class="info-item">
          <span class="info-label">Status</span>
          <StatusBadge :status="host.status" />
        </div>
        <div class="info-item">
          <span class="info-label">OS</span>
          <span class="info-value">{{ host.os || 'Unknown' }}</span>
        </div>
        <div class="info-item">
          <span class="info-label">MAC Address</span>
          <span class="info-value mono">{{ host.mac_address || 'N/A' }}</span>
        </div>
        <div class="info-item">
          <span class="info-label">Vendor</span>
          <span class="info-value">{{ host.vendor || 'Unknown' }}</span>
        </div>
        <div class="info-item">
          <span class="info-label">First Seen</span>
          <span class="info-value">{{ formatDate(host.first_seen) }}</span>
        </div>
        <div class="info-item">
          <span class="info-label">Last Seen</span>
          <span class="info-value">{{ formatDate(host.last_seen) }}</span>
        </div>
      </div>
      <div v-if="host.notes" class="host-notes">
        <span class="info-label">Notes</span>
        <p>{{ host.notes }}</p>
      </div>
      <div v-if="host.tags.length > 0" class="host-tags">
        <span class="tag" v-for="tag in host.tags" :key="tag">{{ tag }}</span>
      </div>
    </BaseCard>

    <PortTable v-if="host.ports && host.ports.length > 0" :ports="host.ports" />
    <ServiceList v-if="host.services && host.services.length > 0" :services="host.services" />

    <BaseCard title="Recent Probes">
      <div class="table-responsive" v-if="probes.length > 0">
        <table>
          <thead>
            <tr>
              <th>Type</th>
              <th>Status</th>
              <th>Latency</th>
              <th>Timestamp</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="probe in probes.slice(0, 10)" :key="probe.id">
              <td>{{ probe.type }}</td>
              <td><StatusBadge :status="probe.status" /></td>
              <td>{{ probe.latency_ms.toFixed(1) }} ms</td>
              <td>{{ formatDate(probe.timestamp) }}</td>
            </tr>
          </tbody>
        </table>
      </div>
      <p v-else style="color: var(--text-muted);">No probe history</p>
    </BaseCard>
  </div>
</template>

<style scoped>
.host-detail {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.info-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
}

.info-item {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.info-label {
  font-size: 12px;
  color: var(--text-muted);
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.info-value {
  font-size: 14px;
  color: var(--text-primary);
}

.host-notes {
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid var(--border-color);
}

.host-tags {
  display: flex;
  gap: 6px;
  margin-top: 12px;
  flex-wrap: wrap;
}

@media (max-width: 768px) {
  .info-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>
