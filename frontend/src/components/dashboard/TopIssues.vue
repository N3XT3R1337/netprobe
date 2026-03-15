<script setup lang="ts">
import StatusBadge from '@/components/common/StatusBadge.vue'
import type { TopIssue } from '@/types'
import { format } from 'date-fns'

defineProps<{
  issues: TopIssue[]
}>()

function formatTime(ts: string): string {
  return format(new Date(ts), 'MMM d, HH:mm')
}
</script>

<template>
  <div class="top-issues-card">
    <h3 class="section-title">Top Issues</h3>
    <div class="issues-list">
      <div v-for="issue in issues" :key="issue.id" class="issue-item">
        <StatusBadge :status="issue.severity" />
        <div class="issue-body">
          <div class="issue-host">{{ issue.hostname || issue.host_ip }}</div>
          <div class="issue-desc">{{ issue.issue }}</div>
        </div>
        <span class="issue-since">{{ formatTime(issue.since) }}</span>
      </div>
      <div v-if="issues.length === 0" class="empty-issues">No active issues</div>
    </div>
  </div>
</template>

<style scoped>
.top-issues-card {
  background: var(--bg-secondary);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-lg);
  padding: 20px;
}

.issues-list {
  max-height: 360px;
  overflow-y: auto;
}

.issue-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px 0;
  border-bottom: 1px solid var(--border-color);
}

.issue-item:last-child {
  border-bottom: none;
}

.issue-body {
  flex: 1;
  min-width: 0;
}

.issue-host {
  font-size: 13px;
  font-weight: 600;
  color: var(--text-primary);
}

.issue-desc {
  font-size: 12px;
  color: var(--text-secondary);
  margin-top: 2px;
}

.issue-since {
  font-size: 11px;
  color: var(--text-muted);
  white-space: nowrap;
}

.empty-issues {
  color: var(--text-muted);
  text-align: center;
  padding: 24px;
  font-size: 14px;
}
</style>
