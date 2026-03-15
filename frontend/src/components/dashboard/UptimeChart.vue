<script setup lang="ts">
import { computed } from 'vue'
import { Bar } from 'vue-chartjs'
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend
} from 'chart.js'
import type { UptimeEntry } from '@/types'

ChartJS.register(CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend)

const props = defineProps<{
  entries: UptimeEntry[]
}>()

const chartData = computed(() => ({
  labels: props.entries.map(e => e.hostname || e.host_id.slice(0, 8)),
  datasets: [
    {
      label: 'Uptime %',
      data: props.entries.map(e => e.uptime_percent),
      backgroundColor: props.entries.map(e => {
        if (e.uptime_percent >= 99) return 'rgba(63, 185, 80, 0.7)'
        if (e.uptime_percent >= 95) return 'rgba(210, 153, 34, 0.7)'
        return 'rgba(248, 81, 73, 0.7)'
      }),
      borderRadius: 4,
      borderSkipped: false
    }
  ]
}))

const chartOptions = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: { display: false },
    tooltip: {
      backgroundColor: '#161b22',
      borderColor: '#30363d',
      borderWidth: 1,
      titleColor: '#c9d1d9',
      bodyColor: '#8b949e',
      callbacks: {
        label: (ctx: any) => `Uptime: ${ctx.raw.toFixed(2)}%`
      }
    }
  },
  scales: {
    x: {
      grid: { color: 'rgba(48, 54, 61, 0.5)' },
      ticks: { color: '#8b949e', font: { size: 11 } }
    },
    y: {
      min: 0,
      max: 100,
      grid: { color: 'rgba(48, 54, 61, 0.5)' },
      ticks: {
        color: '#8b949e',
        font: { size: 11 },
        callback: (v: any) => `${v}%`
      }
    }
  }
}
</script>

<template>
  <div class="uptime-chart-card">
    <h3 class="section-title">Uptime by Host</h3>
    <div class="chart-container">
      <Bar v-if="entries.length > 0" :data="chartData" :options="chartOptions" />
      <div v-else class="empty-chart">No uptime data available</div>
    </div>
  </div>
</template>

<style scoped>
.uptime-chart-card {
  background: var(--bg-secondary);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-lg);
  padding: 20px;
}

.chart-container {
  height: 280px;
  position: relative;
}

.empty-chart {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 100%;
  color: var(--text-muted);
  font-size: 14px;
}
</style>
