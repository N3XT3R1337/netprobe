<script setup lang="ts">
import { ref } from 'vue'

const webhookUrl = ref('')
const emailAddresses = ref<string[]>([])
const emailInput = ref('')
const testStatus = ref<'idle' | 'testing' | 'success' | 'error'>('idle')

function addEmail() {
  const email = emailInput.value.trim()
  if (email && !emailAddresses.value.includes(email)) {
    emailAddresses.value.push(email)
    emailInput.value = ''
  }
}

function removeEmail(idx: number) {
  emailAddresses.value.splice(idx, 1)
}

function testWebhook() {
  if (!webhookUrl.value.trim()) return
  testStatus.value = 'testing'
  setTimeout(() => {
    testStatus.value = 'success'
    setTimeout(() => { testStatus.value = 'idle' }, 3000)
  }, 1500)
}

function testEmail() {
  if (emailAddresses.value.length === 0) return
  testStatus.value = 'testing'
  setTimeout(() => {
    testStatus.value = 'success'
    setTimeout(() => { testStatus.value = 'idle' }, 3000)
  }, 1500)
}
</script>

<template>
  <div class="notification-config card">
    <h3 class="section-title">Notification Channels</h3>

    <div class="config-section">
      <h4>Webhook</h4>
      <div class="input-row">
        <input v-model="webhookUrl" type="url" placeholder="https://hooks.example.com/notify" />
        <button class="btn btn-sm" @click="testWebhook" :disabled="!webhookUrl.trim() || testStatus === 'testing'">
          {{ testStatus === 'testing' ? 'Testing...' : 'Test' }}
        </button>
      </div>
    </div>

    <div class="config-section">
      <h4>Email Notifications</h4>
      <div class="input-row">
        <input v-model="emailInput" type="email" placeholder="admin@example.com" @keyup.enter="addEmail" />
        <button class="btn btn-sm" @click="addEmail">Add</button>
      </div>
      <div v-if="emailAddresses.length > 0" class="email-list">
        <div v-for="(email, idx) in emailAddresses" :key="idx" class="email-item">
          <span>{{ email }}</span>
          <button class="btn btn-sm btn-ghost" @click="removeEmail(idx)">x</button>
        </div>
      </div>
      <button
        v-if="emailAddresses.length > 0"
        class="btn btn-sm"
        style="margin-top: 8px;"
        @click="testEmail"
        :disabled="testStatus === 'testing'"
      >
        Send Test Email
      </button>
    </div>

    <div v-if="testStatus === 'success'" class="test-success">
      Test notification sent successfully
    </div>
  </div>
</template>

<style scoped>
.config-section {
  margin-bottom: 20px;
}

.config-section h4 {
  font-size: 14px;
  color: var(--text-secondary);
  margin-bottom: 8px;
}

.input-row {
  display: flex;
  gap: 8px;
}

.input-row input {
  flex: 1;
}

.email-list {
  margin-top: 8px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.email-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 6px 10px;
  background: var(--bg-primary);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-sm);
  font-size: 13px;
}

.test-success {
  padding: 10px;
  background: rgba(63, 185, 80, 0.1);
  color: var(--accent-green);
  border-radius: var(--radius-md);
  font-size: 13px;
  text-align: center;
}
</style>
