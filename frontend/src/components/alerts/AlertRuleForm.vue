<script setup lang="ts">
import { ref, watch } from 'vue'
import type { AlertRule } from '@/types'

const props = defineProps<{
  visible: boolean
  editRule?: AlertRule | null
}>()

const emit = defineEmits<{
  submit: [data: Omit<AlertRule, 'id' | 'created_at' | 'updated_at'>]
  cancel: []
}>()

const name = ref('')
const description = ref('')
const metric = ref('latency_ms')
const condition = ref<'gt' | 'lt' | 'eq' | 'gte' | 'lte'>('gt')
const threshold = ref(100)
const durationSeconds = ref(60)
const severity = ref<'info' | 'warning' | 'critical'>('warning')
const enabled = ref(true)
const notificationChannels = ref<string[]>([])
const escalationMinutes = ref(30)
const channelInput = ref('')

watch(() => props.editRule, (rule) => {
  if (rule) {
    name.value = rule.name
    description.value = rule.description
    metric.value = rule.metric
    condition.value = rule.condition
    threshold.value = rule.threshold
    durationSeconds.value = rule.duration_seconds
    severity.value = rule.severity
    enabled.value = rule.enabled
    notificationChannels.value = [...rule.notification_channels]
    escalationMinutes.value = rule.escalation_minutes
  } else {
    resetForm()
  }
}, { immediate: true })

function resetForm() {
  name.value = ''
  description.value = ''
  metric.value = 'latency_ms'
  condition.value = 'gt'
  threshold.value = 100
  durationSeconds.value = 60
  severity.value = 'warning'
  enabled.value = true
  notificationChannels.value = []
  escalationMinutes.value = 30
  channelInput.value = ''
}

function addChannel() {
  const ch = channelInput.value.trim()
  if (ch && !notificationChannels.value.includes(ch)) {
    notificationChannels.value.push(ch)
    channelInput.value = ''
  }
}

function removeChannel(idx: number) {
  notificationChannels.value.splice(idx, 1)
}

function handleSubmit() {
  if (!name.value.trim()) return
  emit('submit', {
    name: name.value.trim(),
    description: description.value.trim(),
    metric: metric.value,
    condition: condition.value,
    threshold: threshold.value,
    duration_seconds: durationSeconds.value,
    severity: severity.value,
    enabled: enabled.value,
    notification_channels: notificationChannels.value,
    escalation_minutes: escalationMinutes.value
  })
}
</script>

<template>
  <Teleport to="body">
    <div v-if="visible" class="modal-overlay" @click.self="emit('cancel')">
      <div class="modal-content" style="min-width: 500px;">
        <h3 style="margin-bottom: 20px;">{{ editRule ? 'Edit Alert Rule' : 'Create Alert Rule' }}</h3>
        <form @submit.prevent="handleSubmit">
          <div class="form-group">
            <label>Name</label>
            <input v-model="name" type="text" placeholder="High Latency Alert" />
          </div>
          <div class="form-group">
            <label>Description</label>
            <textarea v-model="description" rows="2" placeholder="Alert description"></textarea>
          </div>
          <div class="form-row">
            <div class="form-group">
              <label>Metric</label>
              <select v-model="metric">
                <option value="latency_ms">Latency (ms)</option>
                <option value="packet_loss">Packet Loss (%)</option>
                <option value="jitter_ms">Jitter (ms)</option>
                <option value="response_time">Response Time (ms)</option>
                <option value="uptime">Uptime (%)</option>
              </select>
            </div>
            <div class="form-group">
              <label>Condition</label>
              <select v-model="condition">
                <option value="gt">Greater Than</option>
                <option value="gte">Greater or Equal</option>
                <option value="lt">Less Than</option>
                <option value="lte">Less or Equal</option>
                <option value="eq">Equal To</option>
              </select>
            </div>
          </div>
          <div class="form-row">
            <div class="form-group">
              <label>Threshold</label>
              <input v-model.number="threshold" type="number" step="any" />
            </div>
            <div class="form-group">
              <label>Duration (seconds)</label>
              <input v-model.number="durationSeconds" type="number" min="0" />
            </div>
          </div>
          <div class="form-row">
            <div class="form-group">
              <label>Severity</label>
              <select v-model="severity">
                <option value="info">Info</option>
                <option value="warning">Warning</option>
                <option value="critical">Critical</option>
              </select>
            </div>
            <div class="form-group">
              <label>Escalation (minutes)</label>
              <input v-model.number="escalationMinutes" type="number" min="0" />
            </div>
          </div>
          <div class="form-group">
            <label>Notification Channels</label>
            <div class="channel-input-row">
              <input v-model="channelInput" type="text" placeholder="webhook:url or email" @keyup.enter.prevent="addChannel" />
              <button type="button" class="btn btn-sm" @click="addChannel">Add</button>
            </div>
            <div v-if="notificationChannels.length > 0" class="channel-tags">
              <span v-for="(ch, idx) in notificationChannels" :key="idx" class="tag">
                {{ ch }}
                <button type="button" class="tag-remove" @click="removeChannel(idx)">x</button>
              </span>
            </div>
          </div>
          <div class="form-group">
            <label class="checkbox-label">
              <input type="checkbox" v-model="enabled" />
              Enabled
            </label>
          </div>
          <div style="display: flex; justify-content: flex-end; gap: 8px; margin-top: 20px;">
            <button type="button" class="btn" @click="emit('cancel')">Cancel</button>
            <button type="submit" class="btn btn-primary">{{ editRule ? 'Update' : 'Create' }}</button>
          </div>
        </form>
      </div>
    </div>
  </Teleport>
</template>

<style scoped>
.channel-input-row {
  display: flex;
  gap: 8px;
}

.channel-input-row input {
  flex: 1;
}

.channel-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-top: 8px;
}

.tag-remove {
  background: none;
  border: none;
  color: var(--text-muted);
  cursor: pointer;
  padding: 0 2px;
  margin-left: 4px;
  font-size: 12px;
}

.tag-remove:hover {
  color: var(--accent-red);
  background: none;
}

.checkbox-label {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  font-size: 14px;
  color: var(--text-primary);
}

.checkbox-label input[type="checkbox"] {
  width: auto;
}
</style>
