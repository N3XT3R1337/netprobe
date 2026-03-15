<script setup lang="ts">
defineProps<{
  title?: string
  subtitle?: string
}>()
</script>

<template>
  <div class="base-card">
    <div v-if="title || $slots.header" class="base-card-header">
      <div>
        <slot name="header">
          <h3 class="base-card-title">{{ title }}</h3>
          <p v-if="subtitle" class="base-card-subtitle">{{ subtitle }}</p>
        </slot>
      </div>
      <div v-if="$slots.actions" class="base-card-actions">
        <slot name="actions" />
      </div>
    </div>
    <div class="base-card-body">
      <slot />
    </div>
  </div>
</template>

<style scoped>
.base-card {
  background: var(--bg-secondary);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-lg);
  padding: 20px;
  box-shadow: var(--card-shadow);
  transition: box-shadow var(--transition-normal);
}

.base-card:hover {
  box-shadow: var(--card-shadow-hover);
}

.base-card-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  margin-bottom: 16px;
}

.base-card-title {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
}

.base-card-subtitle {
  font-size: 12px;
  color: var(--text-muted);
  margin: 2px 0 0;
}

.base-card-actions {
  display: flex;
  gap: 8px;
}
</style>
