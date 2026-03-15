<script setup lang="ts">
defineProps<{
  message: string
  icon?: string
  actionLabel?: string
}>()

const emit = defineEmits<{
  action: []
}>()
</script>

<template>
  <div class="empty-state">
    <div class="empty-icon">{{ icon ?? '?' }}</div>
    <p class="empty-message">{{ message }}</p>
    <button v-if="actionLabel" class="btn btn-primary" @click="emit('action')">
      {{ actionLabel }}
    </button>
  </div>
</template>

<style scoped>
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 48px 24px;
  text-align: center;
}

.empty-icon {
  font-size: 48px;
  margin-bottom: 16px;
  opacity: 0.3;
}

.empty-message {
  font-size: 15px;
  color: var(--text-secondary);
  margin-bottom: 16px;
  max-width: 360px;
}
</style>
