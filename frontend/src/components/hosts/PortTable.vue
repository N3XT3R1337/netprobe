<script setup lang="ts">
import StatusBadge from '@/components/common/StatusBadge.vue'
import BaseCard from '@/components/common/BaseCard.vue'
import type { Port } from '@/types'

defineProps<{
  ports: Port[]
}>()
</script>

<template>
  <BaseCard title="Open Ports">
    <div class="table-responsive">
      <table>
        <thead>
          <tr>
            <th>Port</th>
            <th>Protocol</th>
            <th>State</th>
            <th>Service</th>
            <th>Version</th>
            <th>Banner</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="port in ports" :key="`${port.number}-${port.protocol}`">
            <td class="mono">{{ port.number }}</td>
            <td>{{ port.protocol.toUpperCase() }}</td>
            <td><StatusBadge :status="port.state" /></td>
            <td>{{ port.service || '-' }}</td>
            <td>{{ port.version || '-' }}</td>
            <td class="mono truncate" style="max-width: 200px;">{{ port.banner || '-' }}</td>
          </tr>
        </tbody>
      </table>
    </div>
  </BaseCard>
</template>
