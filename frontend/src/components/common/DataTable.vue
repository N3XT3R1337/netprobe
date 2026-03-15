<script setup lang="ts">
import { ref, computed } from 'vue'

const props = defineProps<{
  columns: Array<{ key: string; label: string; sortable?: boolean; width?: string }>
  rows: Array<Record<string, any>>
  pageSize?: number
  totalItems?: number
  currentPage?: number
}>()

const emit = defineEmits<{
  sort: [key: string, direction: 'asc' | 'desc']
  pageChange: [page: number]
  rowClick: [row: Record<string, any>]
}>()

const sortKey = ref('')
const sortDir = ref<'asc' | 'desc'>('asc')

const totalPages = computed(() => {
  if (!props.totalItems || !props.pageSize) return 1
  return Math.ceil(props.totalItems / props.pageSize)
})

function handleSort(key: string, sortable?: boolean) {
  if (!sortable) return
  if (sortKey.value === key) {
    sortDir.value = sortDir.value === 'asc' ? 'desc' : 'asc'
  } else {
    sortKey.value = key
    sortDir.value = 'asc'
  }
  emit('sort', sortKey.value, sortDir.value)
}

function goToPage(page: number) {
  if (page < 1 || page > totalPages.value) return
  emit('pageChange', page)
}
</script>

<template>
  <div class="data-table-wrapper">
    <div class="table-responsive">
      <table>
        <thead>
          <tr>
            <th
              v-for="col in columns"
              :key="col.key"
              :class="{ sortable: col.sortable }"
              :style="col.width ? { width: col.width } : {}"
              @click="handleSort(col.key, col.sortable)"
            >
              {{ col.label }}
              <span v-if="col.sortable && sortKey === col.key" class="sort-indicator">
                {{ sortDir === 'asc' ? '\u2191' : '\u2193' }}
              </span>
            </th>
          </tr>
        </thead>
        <tbody>
          <tr
            v-for="(row, idx) in rows"
            :key="idx"
            @click="emit('rowClick', row)"
            style="cursor: pointer"
          >
            <slot name="row" :row="row" :index="idx">
              <td v-for="col in columns" :key="col.key">{{ row[col.key] }}</td>
            </slot>
          </tr>
          <tr v-if="rows.length === 0">
            <td :colspan="columns.length" class="empty-row">No data available</td>
          </tr>
        </tbody>
      </table>
    </div>
    <div v-if="totalPages > 1" class="pagination">
      <button class="btn btn-sm" :disabled="(currentPage ?? 1) <= 1" @click="goToPage((currentPage ?? 1) - 1)">
        Prev
      </button>
      <span class="page-info">Page {{ currentPage ?? 1 }} of {{ totalPages }}</span>
      <button class="btn btn-sm" :disabled="(currentPage ?? 1) >= totalPages" @click="goToPage((currentPage ?? 1) + 1)">
        Next
      </button>
    </div>
  </div>
</template>

<style scoped>
.data-table-wrapper {
  width: 100%;
}

.sort-indicator {
  margin-left: 4px;
  font-size: 12px;
}

.empty-row {
  text-align: center;
  color: var(--text-muted);
  padding: 32px 16px;
}

.pagination {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  padding: 12px 0;
}

.page-info {
  font-size: 13px;
  color: var(--text-secondary);
}
</style>
