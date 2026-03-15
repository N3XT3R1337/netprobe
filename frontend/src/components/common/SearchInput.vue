<script setup lang="ts">
import { ref, watch } from 'vue'
import { useDebounceFn } from '@vueuse/core'

const props = defineProps<{
  modelValue: string
  placeholder?: string
}>()

const emit = defineEmits<{
  'update:modelValue': [value: string]
}>()

const localValue = ref(props.modelValue)

const debouncedEmit = useDebounceFn((val: string) => {
  emit('update:modelValue', val)
}, 300)

watch(localValue, (val) => {
  debouncedEmit(val)
})

watch(() => props.modelValue, (val) => {
  localValue.value = val
})

function clear() {
  localValue.value = ''
  emit('update:modelValue', '')
}
</script>

<template>
  <div class="search-input-wrapper">
    <span class="search-icon">S</span>
    <input
      v-model="localValue"
      type="text"
      class="search-input"
      :placeholder="placeholder ?? 'Search...'"
    />
    <button v-if="localValue" class="clear-btn" @click="clear">x</button>
  </div>
</template>

<style scoped>
.search-input-wrapper {
  position: relative;
  display: flex;
  align-items: center;
}

.search-icon {
  position: absolute;
  left: 10px;
  font-size: 12px;
  font-weight: 700;
  color: var(--text-muted);
  pointer-events: none;
}

.search-input {
  padding-left: 30px;
  padding-right: 30px;
}

.clear-btn {
  position: absolute;
  right: 6px;
  background: none;
  border: none;
  color: var(--text-muted);
  cursor: pointer;
  font-size: 14px;
  padding: 2px 6px;
  line-height: 1;
}

.clear-btn:hover {
  color: var(--text-primary);
  background: none;
}
</style>
