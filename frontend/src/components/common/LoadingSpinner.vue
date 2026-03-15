<script setup lang="ts">
defineProps<{
  size?: number
  overlay?: boolean
}>()
</script>

<template>
  <div class="loading-wrapper" :class="{ overlay }">
    <div class="spinner" :style="{ width: `${size ?? 32}px`, height: `${size ?? 32}px` }"></div>
  </div>
</template>

<style scoped>
.loading-wrapper {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px;
}

.loading-wrapper.overlay {
  position: absolute;
  inset: 0;
  background: rgba(13, 17, 23, 0.7);
  z-index: 10;
  border-radius: var(--radius-lg);
}

.spinner {
  border: 3px solid var(--border-color);
  border-top-color: var(--accent-blue);
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}
</style>
