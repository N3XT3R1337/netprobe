<script setup lang="ts">
import StatusBadge from '@/components/common/StatusBadge.vue'
import type { SSLCertificate } from '@/types'
import { format } from 'date-fns'

defineProps<{
  cert: SSLCertificate
}>()

const emit = defineEmits<{
  close: []
}>()

function formatDate(ts: string): string {
  return format(new Date(ts), 'MMM d, yyyy HH:mm')
}
</script>

<template>
  <div class="modal-overlay" @click.self="emit('close')">
    <div class="modal-content" style="min-width: 520px;">
      <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px;">
        <h3>SSL Certificate Details</h3>
        <button class="btn btn-sm btn-ghost" @click="emit('close')">X</button>
      </div>

      <div class="cert-details">
        <div class="detail-row">
          <span class="label">Hostname</span>
          <span class="value mono">{{ cert.hostname }}:{{ cert.port }}</span>
        </div>
        <div class="detail-row">
          <span class="label">Subject</span>
          <span class="value">{{ cert.subject }}</span>
        </div>
        <div class="detail-row">
          <span class="label">Issuer</span>
          <span class="value">{{ cert.issuer }}</span>
        </div>
        <div class="detail-row">
          <span class="label">Serial Number</span>
          <span class="value mono" style="font-size: 11px;">{{ cert.serial_number }}</span>
        </div>
        <div class="detail-row">
          <span class="label">Valid From</span>
          <span class="value">{{ formatDate(cert.not_before) }}</span>
        </div>
        <div class="detail-row">
          <span class="label">Valid Until</span>
          <span class="value">{{ formatDate(cert.not_after) }}</span>
        </div>
        <div class="detail-row">
          <span class="label">Days Remaining</span>
          <span class="value" :style="{ color: cert.days_remaining <= 14 ? 'var(--accent-red)' : 'var(--accent-green)' }">
            {{ cert.days_remaining }} days
          </span>
        </div>
        <div class="detail-row">
          <span class="label">Chain Valid</span>
          <StatusBadge :status="cert.chain_valid ? 'up' : 'down'" />
        </div>
        <div v-if="cert.chain_errors.length > 0" class="chain-errors">
          <span class="label">Chain Errors</span>
          <ul>
            <li v-for="(err, idx) in cert.chain_errors" :key="idx">{{ err }}</li>
          </ul>
        </div>
        <div class="detail-row">
          <span class="label">Protocol</span>
          <span class="value">{{ cert.protocol }}</span>
        </div>
        <div class="detail-row">
          <span class="label">Cipher</span>
          <span class="value mono">{{ cert.cipher }}</span>
        </div>
        <div class="detail-row">
          <span class="label">Key Size</span>
          <span class="value">{{ cert.key_size }} bit</span>
        </div>
        <div class="detail-row">
          <span class="label">SHA-256 Fingerprint</span>
          <span class="value mono" style="font-size: 10px; word-break: break-all;">{{ cert.fingerprint_sha256 }}</span>
        </div>
        <div v-if="cert.san_names.length > 0" class="san-section">
          <span class="label">Subject Alt Names</span>
          <div class="san-tags">
            <span v-for="(san, idx) in cert.san_names" :key="idx" class="tag">{{ san }}</span>
          </div>
        </div>
      </div>

      <div v-if="cert.days_remaining <= 30" class="renewal-notice">
        This certificate expires in {{ cert.days_remaining }} days. Consider renewing it soon.
      </div>
    </div>
  </div>
</template>

<style scoped>
.cert-details {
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

.label {
  font-size: 13px;
  color: var(--text-muted);
  flex-shrink: 0;
  margin-right: 12px;
}

.value {
  font-size: 13px;
  color: var(--text-primary);
  text-align: right;
}

.chain-errors {
  padding: 8px 0;
  border-bottom: 1px solid var(--border-color);
}

.chain-errors ul {
  margin-top: 4px;
  padding-left: 20px;
}

.chain-errors li {
  font-size: 12px;
  color: var(--accent-red);
}

.san-section {
  padding: 8px 0;
}

.san-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
  margin-top: 6px;
}

.renewal-notice {
  margin-top: 16px;
  padding: 12px;
  background: rgba(210, 153, 34, 0.1);
  border: 1px solid rgba(210, 153, 34, 0.3);
  border-radius: var(--radius-md);
  color: var(--accent-yellow);
  font-size: 13px;
}
</style>
