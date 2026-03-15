<script setup lang="ts">
import { ref, watch } from 'vue'

const props = defineProps<{
  initialData?: { ip: string; hostname: string; notes: string }
}>()

const emit = defineEmits<{
  submit: [data: { ip: string; hostname: string; notes: string }]
  cancel: []
}>()

const ip = ref(props.initialData?.ip ?? '')
const hostname = ref(props.initialData?.hostname ?? '')
const notes = ref(props.initialData?.notes ?? '')
const errors = ref<Record<string, string>>({})

watch(() => props.initialData, (val) => {
  if (val) {
    ip.value = val.ip
    hostname.value = val.hostname
    notes.value = val.notes
  }
})

function validate(): boolean {
  errors.value = {}
  const ipPattern = /^(\d{1,3}\.){3}\d{1,3}$/
  if (!ip.value.trim()) {
    errors.value.ip = 'IP address is required'
  } else if (!ipPattern.test(ip.value.trim())) {
    errors.value.ip = 'Invalid IP address format'
  }
  return Object.keys(errors.value).length === 0
}

function handleSubmit() {
  if (!validate()) return
  emit('submit', {
    ip: ip.value.trim(),
    hostname: hostname.value.trim(),
    notes: notes.value.trim()
  })
}
</script>

<template>
  <form class="host-form" @submit.prevent="handleSubmit">
    <div class="form-group">
      <label>IP Address</label>
      <input v-model="ip" type="text" placeholder="192.168.1.1" />
      <span v-if="errors.ip" class="form-error">{{ errors.ip }}</span>
    </div>
    <div class="form-group">
      <label>Hostname</label>
      <input v-model="hostname" type="text" placeholder="server-01" />
    </div>
    <div class="form-group">
      <label>Notes</label>
      <textarea v-model="notes" rows="3" placeholder="Optional notes about this host"></textarea>
    </div>
    <div class="form-actions">
      <button type="button" class="btn" @click="emit('cancel')">Cancel</button>
      <button type="submit" class="btn btn-primary">Save Host</button>
    </div>
  </form>
</template>

<style scoped>
.host-form {
  max-width: 500px;
}

.form-error {
  font-size: 12px;
  color: var(--accent-red);
  margin-top: 4px;
  display: block;
}

.form-actions {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
  margin-top: 20px;
}
</style>
