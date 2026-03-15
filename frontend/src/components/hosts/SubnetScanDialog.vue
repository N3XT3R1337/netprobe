<script setup lang="ts">
import { ref } from 'vue'
import { scanSubnet } from '@/api/hosts'

defineProps<{
  visible: boolean
}>()

const emit = defineEmits<{
  close: []
  started: [taskId: string]
}>()

const cidr = ref('')
const scanning = ref(false)
const error = ref('')

async function handleScan() {
  if (!cidr.value.trim()) {
    error.value = 'CIDR is required (e.g. 192.168.1.0/24)'
    return
  }
  error.value = ''
  scanning.value = true
  try {
    const result = await scanSubnet(cidr.value.trim())
    emit('started', result.task_id)
    cidr.value = ''
    emit('close')
  } catch (e: any) {
    error.value = e?.response?.data?.detail ?? 'Scan failed'
  } finally {
    scanning.value = false
  }
}
</script>

<template>
  <Teleport to="body">
    <div v-if="visible" class="modal-overlay" @click.self="emit('close')">
      <div class="modal-content">
        <h3 style="margin-bottom: 16px;">Subnet Scan</h3>
        <p style="color: var(--text-secondary); font-size: 14px; margin-bottom: 16px;">
          Enter a CIDR range to discover hosts on the network.
        </p>
        <div class="form-group">
          <label>CIDR Range</label>
          <input
            v-model="cidr"
            type="text"
            placeholder="192.168.1.0/24"
            @keyup.enter="handleScan"
          />
          <span v-if="error" style="color: var(--accent-red); font-size: 12px; margin-top: 4px; display: block;">{{ error }}</span>
        </div>
        <div v-if="scanning" class="scanning-indicator">
          <div class="scan-progress"></div>
          <span>Scanning network...</span>
        </div>
        <div style="display: flex; justify-content: flex-end; gap: 8px; margin-top: 20px;">
          <button class="btn" @click="emit('close')" :disabled="scanning">Cancel</button>
          <button class="btn btn-primary" @click="handleScan" :disabled="scanning">
            {{ scanning ? 'Scanning...' : 'Start Scan' }}
          </button>
        </div>
      </div>
    </div>
  </Teleport>
</template>

<style scoped>
.scanning-indicator {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px;
  background: var(--bg-primary);
  border-radius: var(--radius-md);
  font-size: 13px;
  color: var(--text-secondary);
}

.scan-progress {
  width: 16px;
  height: 16px;
  border: 2px solid var(--border-color);
  border-top-color: var(--accent-blue);
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}
</style>
