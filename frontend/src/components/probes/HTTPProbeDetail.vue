<script setup lang="ts">
import StatusBadge from '@/components/common/StatusBadge.vue'
import BaseCard from '@/components/common/BaseCard.vue'
import type { ProbeResult } from '@/types'

defineProps<{
  result: ProbeResult
}>()
</script>

<template>
  <BaseCard title="HTTP Probe Details">
    <div class="detail-grid">
      <div class="detail-section">
        <h4>Response</h4>
        <div class="detail-row">
          <span class="detail-label">Status Code</span>
          <span class="detail-value">{{ result.details.status_code ?? 'N/A' }}</span>
        </div>
        <div class="detail-row">
          <span class="detail-label">Body Size</span>
          <span class="detail-value">{{ result.details.body_size ? `${result.details.body_size} bytes` : 'N/A' }}</span>
        </div>
        <div class="detail-row">
          <span class="detail-label">Overall Status</span>
          <StatusBadge :status="result.status" />
        </div>
      </div>
      <div class="detail-section">
        <h4>Timing Breakdown</h4>
        <div class="timing-bars">
          <div class="timing-item">
            <span class="timing-label">DNS Lookup</span>
            <div class="timing-bar-wrapper">
              <div class="timing-bar dns" :style="{ width: `${Math.min((result.details.dns_lookup_ms ?? 0) / (result.latency_ms || 1) * 100, 100)}%` }"></div>
            </div>
            <span class="timing-value">{{ (result.details.dns_lookup_ms ?? 0).toFixed(1) }}ms</span>
          </div>
          <div class="timing-item">
            <span class="timing-label">TCP Connect</span>
            <div class="timing-bar-wrapper">
              <div class="timing-bar tcp" :style="{ width: `${Math.min((result.details.tcp_connect_ms ?? 0) / (result.latency_ms || 1) * 100, 100)}%` }"></div>
            </div>
            <span class="timing-value">{{ (result.details.tcp_connect_ms ?? 0).toFixed(1) }}ms</span>
          </div>
          <div class="timing-item">
            <span class="timing-label">TLS Handshake</span>
            <div class="timing-bar-wrapper">
              <div class="timing-bar tls" :style="{ width: `${Math.min((result.details.tls_handshake_ms ?? 0) / (result.latency_ms || 1) * 100, 100)}%` }"></div>
            </div>
            <span class="timing-value">{{ (result.details.tls_handshake_ms ?? 0).toFixed(1) }}ms</span>
          </div>
          <div class="timing-item">
            <span class="timing-label">TTFB</span>
            <div class="timing-bar-wrapper">
              <div class="timing-bar ttfb" :style="{ width: `${Math.min((result.details.ttfb_ms ?? 0) / (result.latency_ms || 1) * 100, 100)}%` }"></div>
            </div>
            <span class="timing-value">{{ (result.details.ttfb_ms ?? 0).toFixed(1) }}ms</span>
          </div>
        </div>
      </div>
    </div>
    <div v-if="result.details.ssl_info" class="ssl-section">
      <h4>SSL Info</h4>
      <div class="detail-row">
        <span class="detail-label">Protocol</span>
        <span class="detail-value">{{ result.details.ssl_info.protocol }}</span>
      </div>
      <div class="detail-row">
        <span class="detail-label">Cipher</span>
        <span class="detail-value mono">{{ result.details.ssl_info.cipher }}</span>
      </div>
      <div class="detail-row">
        <span class="detail-label">Valid</span>
        <StatusBadge :status="result.details.ssl_info.valid ? 'up' : 'down'" />
      </div>
    </div>
    <div v-if="result.details.headers" class="headers-section">
      <h4>Response Headers</h4>
      <div class="headers-list">
        <div v-for="(val, key) in result.details.headers" :key="key" class="header-item">
          <span class="header-key mono">{{ key }}</span>
          <span class="header-val">{{ val }}</span>
        </div>
      </div>
    </div>
  </BaseCard>
</template>

<style scoped>
.detail-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 24px;
}

.detail-section h4 {
  font-size: 13px;
  font-weight: 600;
  color: var(--text-secondary);
  margin-bottom: 12px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.detail-row {
  display: flex;
  justify-content: space-between;
  padding: 6px 0;
  border-bottom: 1px solid var(--border-color);
}

.detail-label {
  font-size: 13px;
  color: var(--text-muted);
}

.detail-value {
  font-size: 13px;
  color: var(--text-primary);
  font-weight: 500;
}

.timing-bars {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.timing-item {
  display: grid;
  grid-template-columns: 100px 1fr 60px;
  align-items: center;
  gap: 8px;
}

.timing-label {
  font-size: 12px;
  color: var(--text-secondary);
}

.timing-bar-wrapper {
  height: 8px;
  background: var(--bg-primary);
  border-radius: 4px;
  overflow: hidden;
}

.timing-bar {
  height: 100%;
  border-radius: 4px;
  min-width: 2px;
}

.timing-bar.dns { background: var(--accent-blue); }
.timing-bar.tcp { background: var(--accent-green); }
.timing-bar.tls { background: var(--accent-purple); }
.timing-bar.ttfb { background: var(--accent-yellow); }

.timing-value {
  font-size: 12px;
  color: var(--text-primary);
  text-align: right;
  font-family: var(--font-mono);
}

.ssl-section, .headers-section {
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid var(--border-color);
}

.ssl-section h4, .headers-section h4 {
  font-size: 13px;
  font-weight: 600;
  color: var(--text-secondary);
  margin-bottom: 12px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.headers-list {
  max-height: 200px;
  overflow-y: auto;
}

.header-item {
  display: flex;
  gap: 12px;
  padding: 4px 0;
  font-size: 12px;
  border-bottom: 1px solid var(--border-color);
}

.header-key {
  color: var(--accent-blue);
  min-width: 160px;
  flex-shrink: 0;
}

.header-val {
  color: var(--text-secondary);
  word-break: break-all;
}
</style>
