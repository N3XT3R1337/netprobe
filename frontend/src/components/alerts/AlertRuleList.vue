<script setup lang="ts">
import StatusBadge from '@/components/common/StatusBadge.vue'
import type { AlertRule } from '@/types'

defineProps<{
  rules: AlertRule[]
}>()

const emit = defineEmits<{
  edit: [rule: AlertRule]
  delete: [id: string]
  toggle: [id: string, enabled: boolean]
}>()

const conditionLabels: Record<string, string> = {
  gt: '>',
  gte: '>=',
  lt: '<',
  lte: '<=',
  eq: '='
}
</script>

<template>
  <div class="rule-list">
    <div class="table-responsive">
      <table>
        <thead>
          <tr>
            <th>Name</th>
            <th>Metric</th>
            <th>Condition</th>
            <th>Severity</th>
            <th>Enabled</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="rule in rules" :key="rule.id">
            <td>
              <div>{{ rule.name }}</div>
              <div style="font-size: 11px; color: var(--text-muted);">{{ rule.description }}</div>
            </td>
            <td>{{ rule.metric }}</td>
            <td class="mono">{{ conditionLabels[rule.condition] || rule.condition }} {{ rule.threshold }}</td>
            <td><StatusBadge :status="rule.severity" /></td>
            <td>
              <button
                class="toggle-btn"
                :class="{ active: rule.enabled }"
                @click="emit('toggle', rule.id, !rule.enabled)"
              >
                <span class="toggle-dot"></span>
              </button>
            </td>
            <td>
              <div style="display: flex; gap: 4px;">
                <button class="btn btn-sm" @click="emit('edit', rule)">Edit</button>
                <button class="btn btn-sm btn-danger" @click="emit('delete', rule.id)">Del</button>
              </div>
            </td>
          </tr>
          <tr v-if="rules.length === 0">
            <td colspan="6" style="text-align: center; color: var(--text-muted); padding: 32px;">No alert rules configured</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<style scoped>
.toggle-btn {
  width: 36px;
  height: 20px;
  border-radius: 10px;
  border: none;
  background: var(--bg-tertiary);
  cursor: pointer;
  position: relative;
  padding: 0;
  transition: background 0.2s ease;
}

.toggle-btn.active {
  background: var(--accent-green);
}

.toggle-dot {
  position: absolute;
  top: 2px;
  left: 2px;
  width: 16px;
  height: 16px;
  border-radius: 50%;
  background: white;
  transition: transform 0.2s ease;
}

.toggle-btn.active .toggle-dot {
  transform: translateX(16px);
}
</style>
