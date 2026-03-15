<script setup lang="ts">
import { format } from 'date-fns'
import type { RecentEvent } from '@/types'

defineProps<{
  events: RecentEvent[]
}>()

function getTypeIcon(type: string): string {
  const icons: Record<string, string> = {
    host_up: '\u2191',
    host_down: '\u2193',
    alert_fired: '!',
    alert_resolved: '\u2713',
    probe_failed: '\u2717',
    ssl_expiring: '\u26A0'
  }
  return icons[type] ?? '\u2022'
}

function getSeverityClass(severity: string): string {
  if (severity === 'critical') return 'severity-critical'
  if (severity === 'warning') return 'severity-warning'
  return 'severity-info'
}

function formatTime(ts: string): string {
  return format(new Date(ts), 'MMM d, HH:mm:ss')
}
</script>

<template>
  <div class="recent-events-card">
    <h3 class="section-title">Recent Events</h3>
    <div class="events-list">
      <div
        v-for="event in events"
        :key="event.id"
        class="event-item"
      >
        <span class="event-icon" :class="getSeverityClass(event.severity)">
          {{ getTypeIcon(event.type) }}
        </span>
        <div class="event-body">
          <span class="event-message">{{ event.message }}</span>
          <span class="event-time">{{ formatTime(event.timestamp) }}</span>
        </div>
      </div>
      <div v-if="events.length === 0" class="empty-events">No recent events</div>
    </div>
  </div>
</template>

<style scoped>
.recent-events-card {
  background: var(--bg-secondary);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-lg);
  padding: 20px;
}

.events-list {
  max-height: 360px;
  overflow-y: auto;
}

.event-item {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  padding: 10px 0;
  border-bottom: 1px solid var(--border-color);
}

.event-item:last-child {
  border-bottom: none;
}

.event-icon {
  width: 24px;
  height: 24px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  font-size: 12px;
  font-weight: 700;
  flex-shrink: 0;
}

.severity-critical {
  background: rgba(248, 81, 73, 0.15);
  color: var(--accent-red);
}

.severity-warning {
  background: rgba(210, 153, 34, 0.15);
  color: var(--accent-yellow);
}

.severity-info {
  background: rgba(88, 166, 255, 0.15);
  color: var(--accent-blue);
}

.event-body {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 0;
}

.event-message {
  font-size: 13px;
  color: var(--text-primary);
  line-height: 1.4;
}

.event-time {
  font-size: 11px;
  color: var(--text-muted);
}

.empty-events {
  color: var(--text-muted);
  text-align: center;
  padding: 24px;
  font-size: 14px;
}
</style>
