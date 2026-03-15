<script setup lang="ts">
import { ref } from 'vue'
import { runTraceroute } from '@/api/traceroute'
import type { TracerouteResult } from '@/types'

const emit = defineEmits<{
  result: [result: TracerouteResult]
}>()

const target = ref('')
const maxHops = ref(30)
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
    const result = await runTraceroute(target.value.trim(), maxHops.value)
    emit('result', result)
  } catch (e: any) {
    error.value = e?.response?.data?.detail ?? 'Traceroute failed'
  } finally {
    running.value = false
  }
}
</script>

<template>
  <div class="traceroute-form card">
    <h3 style="margin-bottom: 16px;">Run Traceroute</h3>
    <div class="form-row">
      <div class="form-group">
        <label>Target</label>
        <input v-model="target" type="text" placeholder="8.8.8.8 or example.com" @keyup.enter="execute" />
      </div>
      <div class="form-group" style="max-width: 120px;">
        <label>Max Hops</label>
        <input v-model.number="maxHops" type="number" min="1" max="64" />
      </div>
    </div>
    <span v-if="error" style="color: var(--accent-red); font-size: 12px; display: block; margin-bottom: 12px;">{{ error }}</span>
    <button class="btn btn-primary" :disabled="running" @click="execute">
      {{ running ? 'Running...' : 'Run Traceroute' }}
    </button>
  </div>
</template>
