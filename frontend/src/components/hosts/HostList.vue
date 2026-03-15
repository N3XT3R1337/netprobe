<script setup lang="ts">
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import StatusBadge from '@/components/common/StatusBadge.vue'
import SearchInput from '@/components/common/SearchInput.vue'
import type { Host } from '@/types'
import { format } from 'date-fns'

const props = defineProps<{
  hosts: Host[]
  loading: boolean
}>()

const emit = defineEmits<{
  search: [query: string]
}>()

const router = useRouter()
const searchQuery = ref('')
const statusFilter = ref('all')

const filteredHosts = computed(() => {
  if (statusFilter.value === 'all') return props.hosts
  return props.hosts.filter(h => h.status === statusFilter.value)
})

function handleSearch(val: string) {
  searchQuery.value = val
  emit('search', val)
}

function goToHost(host: Host) {
  router.push(`/hosts/${host.id}`)
}

function formatDate(ts: string): string {
  if (!ts) return 'N/A'
  return format(new Date(ts), 'MMM d, HH:mm')
}
</script>

<template>
  <div class="host-list">
    <div class="list-controls">
      <SearchInput :model-value="searchQuery" placeholder="Search hosts..." @update:model-value="handleSearch" />
      <select v-model="statusFilter" class="status-filter">
        <option value="all">All Status</option>
        <option value="up">Up</option>
        <option value="down">Down</option>
        <option value="unknown">Unknown</option>
      </select>
    </div>
    <div class="table-responsive">
      <table>
        <thead>
          <tr>
            <th>IP Address</th>
            <th>Hostname</th>
            <th>Status</th>
            <th>OS</th>
            <th>Ports</th>
            <th>Last Seen</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="host in filteredHosts" :key="host.id" @click="goToHost(host)">
            <td class="mono">{{ host.ip }}</td>
            <td>{{ host.hostname || '-' }}</td>
            <td><StatusBadge :status="host.status" /></td>
            <td>{{ host.os || '-' }}</td>
            <td>{{ host.ports?.length ?? 0 }}</td>
            <td>{{ formatDate(host.last_seen) }}</td>
          </tr>
          <tr v-if="filteredHosts.length === 0 && !loading">
            <td colspan="6" style="text-align: center; color: var(--text-muted); padding: 32px;">
              No hosts found
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<style scoped>
.host-list {
  width: 100%;
}

.list-controls {
  display: flex;
  gap: 12px;
  margin-bottom: 16px;
}

.status-filter {
  width: 160px;
}

tbody tr {
  cursor: pointer;
}
</style>
