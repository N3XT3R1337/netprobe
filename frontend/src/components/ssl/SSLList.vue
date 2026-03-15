<script setup lang="ts">
import StatusBadge from '@/components/common/StatusBadge.vue'
import type { SSLCertificate } from '@/types'
import { format } from 'date-fns'

defineProps<{
  certificates: SSLCertificate[]
}>()

const emit = defineEmits<{
  select: [cert: SSLCertificate]
}>()

function formatDate(ts: string): string {
  return format(new Date(ts), 'MMM d, yyyy')
}

function getDaysStatus(days: number): string {
  if (days <= 0) return 'critical'
  if (days <= 14) return 'warning'
  return 'up'
}
</script>

<template>
  <div class="ssl-list">
    <div class="table-responsive">
      <table>
        <thead>
          <tr>
            <th>Hostname</th>
            <th>Issuer</th>
            <th>Expires</th>
            <th>Days Left</th>
            <th>Chain</th>
            <th>Last Checked</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="cert in certificates" :key="cert.id" @click="emit('select', cert)" style="cursor: pointer;">
            <td class="mono">{{ cert.hostname }}</td>
            <td>{{ cert.issuer }}</td>
            <td>{{ formatDate(cert.not_after) }}</td>
            <td>
              <StatusBadge :status="getDaysStatus(cert.days_remaining)">
              </StatusBadge>
              <span style="margin-left: 6px;">{{ cert.days_remaining }}d</span>
            </td>
            <td>
              <StatusBadge :status="cert.chain_valid ? 'up' : 'down'" />
            </td>
            <td>{{ formatDate(cert.last_checked) }}</td>
          </tr>
          <tr v-if="certificates.length === 0">
            <td colspan="6" style="text-align: center; color: var(--text-muted); padding: 32px;">No SSL certificates monitored</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>
