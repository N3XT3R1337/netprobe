<script setup lang="ts">
import StatusBadge from '@/components/common/StatusBadge.vue'
import BaseCard from '@/components/common/BaseCard.vue'
import type { Alert } from '@/types'
import { format } from 'date-fns'

defineProps<{
  alert: Alert
}>()

const emit = defineEmits<{
  acknowledge: [id: string]
  resolve: [id: string]
  close: []
}>()

function formatDate(ts: string | null): string {
  if (!ts) return 'N/A'
  return format(new Date(ts), 'MMM d, yyyy HH:mm:ss')
}
</script>

<template>
  <div class="alert-detail-overlay modal-overlay" @click.self="emit('close')">
    <div class="modal-content" style="min-width: 500px;">
      <div class="detail-header">
        <h3>Alert Details</h3>
        <button class="btn btn-sm btn-ghost" @click="emit('close')">X</button>
      </div>
      <div class="detail-body">
        <div class="detail-row">
          <span class="detail-label">Rule</span>
          <span class="detail-value">{{ alert.rule_name }}</span>
        </div>
        <div class="detail-row">
          <span class="detail-label">Severity</span>
          <StatusBadge :status="alert.severity" />
        </div>
        <div class="detail-row">
          <span class="detail-label">Status</span>
          <StatusBadge :status="alert.status" />
        </div>
        <div class="detail-row">
          <span class="detail-label">Host</span>
          <span class="detail-value mono">{{ alert.host_ip }}</span>
        </div>
        <div class="detail-row">
          <span class="detail-label">Message</span>
          <span class="detail-value">{{ alert.message }}</span>
        </div>
        <div class="detail-row">
          <span class="detail-label">Metric Value</span>
          <span class="detail-value">{{ alert.metric_value }}</span>
        </div>
        <div class="detail-row">
          <span class="detail-label">Threshold</span>
          <span class="detail-value">{{ alert.threshold }}</span>
        </div>

        <h4 style="margin-top: 20px; margin-bottom: 12px; color: var(--text-secondary);">Timeline</h4>
        <div class="timeline">
          <div class="timeline-item">
            <div class="timeline-dot fired"></div>
            <div class="timeline-content">
              <span class="timeline-label">Fired</span>
              <span class="timeline-time">{{ formatDate(alert.fired_at) }}</span>
            </div>
          </div>
          <div v-if="alert.acknowledged_at" class="timeline-item">
            <div class="timeline-dot acked"></div>
            <div class="timeline-content">
              <span class="timeline-label">Acknowledged{{ alert.acknowledged_by ? ` by ${alert.acknowledged_by}` : '' }}</span>
              <span class="timeline-time">{{ formatDate(alert.acknowledged_at) }}</span>
            </div>
          </div>
          <div v-if="alert.resolved_at" class="timeline-item">
            <div class="timeline-dot resolved"></div>
            <div class="timeline-content">
              <span class="timeline-label">Resolved</span>
              <span class="timeline-time">{{ formatDate(alert.resolved_at) }}</span>
            </div>
          </div>
        </div>

        <div class="detail-actions">
          <button
            v-if="alert.status === 'firing'"
            class="btn"
            @click="emit('acknowledge', alert.id)"
          >
            Acknowledge
          </button>
          <button
            v-if="alert.status !== 'resolved'"
            class="btn btn-success"
            @click="emit('resolve', alert.id)"
          >
            Resolve
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.detail-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20px;
}

.detail-body {
  display: flex;
  flex-direction: column;
}

.detail-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 0;
  border-bottom: 1px solid var(--border-color);
}

.detail-label {
  font-size: 13px;
  color: var(--text-muted);
}

.detail-value {
  font-size: 13px;
  color: var(--text-primary);
  max-width: 300px;
  text-align: right;
}

.timeline {
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding-left: 12px;
  border-left: 2px solid var(--border-color);
}

.timeline-item {
  display: flex;
  align-items: center;
  gap: 12px;
  position: relative;
}

.timeline-dot {
  width: 12px;
  height: 12px;
  border-radius: 50%;
  flex-shrink: 0;
  margin-left: -19px;
}

.timeline-dot.fired { background: var(--accent-red); }
.timeline-dot.acked { background: var(--accent-yellow); }
.timeline-dot.resolved { background: var(--accent-green); }

.timeline-content {
  display: flex;
  flex-direction: column;
}

.timeline-label {
  font-size: 13px;
  color: var(--text-primary);
}

.timeline-time {
  font-size: 11px;
  color: var(--text-muted);
}

.detail-actions {
  display: flex;
  gap: 8px;
  justify-content: flex-end;
  margin-top: 24px;
  padding-top: 16px;
  border-top: 1px solid var(--border-color);
}
</style>
