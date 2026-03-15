<script setup lang="ts">
import { ref } from 'vue'
import { runPing, runHTTP, runTCP, runDNS } from '@/api/probes'
import type { ProbeResult } from '@/types'

const emit = defineEmits<{
  result: [result: ProbeResult]
}>()

const probeType = ref<'ping' | 'http' | 'tcp' | 'dns'>('ping')
const target = ref('')
const port = ref(80)
const httpMethod = ref('GET')
const httpPath = ref('/')
const running = ref(false)
const error = ref('')

async function execute() {
  if (!target.value.trim()) {
    error.value = 'Target is required'
    return
  }
  error.value = ''
  running.value = true
  try {
    let result: ProbeResult
    switch (probeType.value) {
      case 'ping':
        result = await runPing(target.value.trim())
        break
      case 'http':
        result = await runHTTP(target.value.trim(), httpMethod.value, httpPath.value)
        break
      case 'tcp':
        result = await runTCP(target.value.trim(), port.value)
        break
      case 'dns':
        result = await runDNS(target.value.trim())
        break
    }
    emit('result', result)
  } catch (e: any) {
    error.value = e?.response?.data?.detail ?? 'Probe failed'
  } finally {
    running.value = false
  }
}
</script>

<template>
  <div class="probe-form card">
    <h3 style="margin-bottom: 16px;">Run Probe</h3>
    <div class="form-row">
      <div class="form-group">
        <label>Probe Type</label>
        <select v-model="probeType">
          <option value="ping">Ping</option>
          <option value="http">HTTP</option>
          <option value="tcp">TCP</option>
          <option value="dns">DNS</option>
        </select>
      </div>
      <div class="form-group">
        <label>Target</label>
        <input v-model="target" type="text" placeholder="192.168.1.1 or example.com" />
      </div>
    </div>
    <div v-if="probeType === 'tcp'" class="form-row">
      <div class="form-group">
        <label>Port</label>
        <input v-model.number="port" type="number" min="1" max="65535" />
      </div>
    </div>
    <div v-if="probeType === 'http'" class="form-row">
      <div class="form-group">
        <label>Method</label>
        <select v-model="httpMethod">
          <option>GET</option>
          <option>POST</option>
          <option>HEAD</option>
          <option>OPTIONS</option>
        </select>
      </div>
      <div class="form-group">
        <label>Path</label>
        <input v-model="httpPath" type="text" placeholder="/" />
      </div>
    </div>
    <span v-if="error" style="color: var(--accent-red); font-size: 12px; display: block; margin-bottom: 12px;">{{ error }}</span>
    <button class="btn btn-primary" :disabled="running" @click="execute">
      {{ running ? 'Running...' : 'Execute Probe' }}
    </button>
  </div>
</template>

<style scoped>
.probe-form {
  margin-bottom: 20px;
}
</style>
