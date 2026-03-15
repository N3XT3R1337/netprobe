<script setup lang="ts">
import { ref } from 'vue'
import { checkSSL } from '@/api/ssl'
import type { SSLCertificate } from '@/types'

const emit = defineEmits<{
  checked: [cert: SSLCertificate]
}>()

const hostname = ref('')
const port = ref(443)
const checking = ref(false)
const error = ref('')

async function handleCheck() {
  if (!hostname.value.trim()) {
    error.value = 'Hostname is required'
    return
  }
  error.value = ''
  checking.value = true
  try {
    const cert = await checkSSL(hostname.value.trim(), port.value)
    emit('checked', cert)
    hostname.value = ''
  } catch (e: any) {
    error.value = e?.response?.data?.detail ?? 'SSL check failed'
  } finally {
    checking.value = false
  }
}
</script>

<template>
  <div class="ssl-check-form card">
    <h3 style="margin-bottom: 16px;">Check SSL Certificate</h3>
    <div class="form-row">
      <div class="form-group">
        <label>Hostname</label>
        <input v-model="hostname" type="text" placeholder="example.com" @keyup.enter="handleCheck" />
      </div>
      <div class="form-group" style="max-width: 120px;">
        <label>Port</label>
        <input v-model.number="port" type="number" min="1" max="65535" />
      </div>
    </div>
    <span v-if="error" style="color: var(--accent-red); font-size: 12px; display: block; margin-bottom: 12px;">{{ error }}</span>
    <button class="btn btn-primary" :disabled="checking" @click="handleCheck">
      {{ checking ? 'Checking...' : 'Check Certificate' }}
    </button>
  </div>
</template>
