<script setup lang="ts">
import BaseCard from '@/components/common/BaseCard.vue'
import type { ServiceFingerprint } from '@/types'
import { format } from 'date-fns'

defineProps<{
  services: ServiceFingerprint[]
}>()

function formatDate(ts: string): string {
  if (!ts) return 'N/A'
  return format(new Date(ts), 'MMM d, yyyy HH:mm')
}
</script>

<template>
  <BaseCard title="Discovered Services">
    <div class="service-items">
      <div v-for="(svc, idx) in services" :key="idx" class="service-item">
        <div class="service-header">
          <span class="service-name">{{ svc.name }}</span>
          <span class="service-port mono">:{{ svc.port }}</span>
        </div>
        <div class="service-details">
          <span v-if="svc.product">{{ svc.product }}</span>
          <span v-if="svc.version" class="mono">v{{ svc.version }}</span>
          <span v-if="svc.extra_info" class="text-muted">{{ svc.extra_info }}</span>
        </div>
        <div class="service-detected">Detected: {{ formatDate(svc.detected_at) }}</div>
      </div>
    </div>
  </BaseCard>
</template>

<style scoped>
.service-items {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.service-item {
  padding: 12px;
  background: var(--bg-primary);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-md);
}

.service-header {
  display: flex;
  align-items: center;
  gap: 4px;
  margin-bottom: 4px;
}

.service-name {
  font-weight: 600;
  color: var(--accent-blue);
  font-size: 14px;
}

.service-port {
  font-size: 13px;
  color: var(--text-secondary);
}

.service-details {
  display: flex;
  gap: 8px;
  font-size: 13px;
  color: var(--text-secondary);
}

.service-detected {
  font-size: 11px;
  color: var(--text-muted);
  margin-top: 6px;
}
</style>
