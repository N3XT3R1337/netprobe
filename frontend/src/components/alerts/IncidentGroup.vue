<script setup lang="ts">
import StatusBadge from '@/components/common/StatusBadge.vue'
import type { Incident } from '@/types'
import { format } from 'date-fns'

defineProps<{
  incident: Incident
}>()

function formatDate(ts: string | null): string {
  if (!ts) return 'Ongoing'
  return format(new Date(ts), 'MMM d, HH:mm')
}
</script>

<template>
  <div class="incident-group">
    <div class="incident-header">
      <StatusBadge :status="incident.status === 'active' ? 'firing' : 'resolved'" />
      <h4 class="incident-title">{{ incident.title }}</h4>
      <span class="incident-time">{{ formatDate(incident.started_at) }}</span>
    </div>
    <div class="incident-alerts">
      <div v-for="alert in incident.alerts" :key="alert.id" class="incident-alert-item">
        <StatusBadge :status="alert.severity" />
        <span class="alert-msg">{{ alert.message }}</span>
        <span class="alert-host mono">{{ alert.host_ip }}</span>
      </div>
    </div>
    <div v-if="incident.resolved_at" class="incident-resolved">
      Resolved: {{ formatDate(incident.resolved_at) }}
    </div>
  </div>
</template>

<style scoped>
.incident-group {
  background: var(--bg-secondary);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-lg);
  padding: 16px;
  margin-bottom: 12px;
}

.incident-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}

.incident-title {
  flex: 1;
  font-size: 15px;
  font-weight: 600;
  margin: 0;
}

.incident-time {
  font-size: 12px;
  color: var(--text-muted);
}

.incident-alerts {
  display: flex;
  flex-direction: column;
  gap: 6px;
  padding-left: 8px;
  border-left: 2px solid var(--border-color);
}

.incident-alert-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 6px 0;
}

.alert-msg {
  flex: 1;
  font-size: 13px;
  color: var(--text-secondary);
}

.alert-host {
  font-size: 12px;
  color: var(--text-muted);
}

.incident-resolved {
  margin-top: 12px;
  padding-top: 8px;
  border-top: 1px solid var(--border-color);
  font-size: 12px;
  color: var(--accent-green);
}
</style>
