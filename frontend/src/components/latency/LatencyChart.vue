<script setup lang="ts">
import { computed } from 'vue'
import { Line } from 'vue-chartjs'
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler
} from 'chart.js'
import type { LatencyRecord } from '@/types'
import { format } from 'date-fns'

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend, Filler)

const props = defineProps<{
  records: LatencyRecord[]
}>()

const chartData = computed(() => ({
  labels: props.records.map(r => format(new Date(r.timestamp), 'HH:mm')),
  datasets: [
    {
      label: 'Avg',
      data: props.records.map(r => r.avg_ms),
      borderColor: '#58a6ff',
      backgroundColor: 'rgba(88, 166, 255, 0.1)',
      fill: true,
      tension: 0.3,
      pointRadius: 1
    },
    {
      label: 'Min',
      data: props.records.map(r => r.min_ms),
      borderColor: '#3fb950',
      borderDash: [4, 4],
      tension: 0.3,
      pointRadius: 0
    },
    {
      label: 'Max',
      data: props.records.map(r => r.max_ms),
      borderColor: '#f85149',
      borderDash: [4, 4],
      tension: 0.3,
      pointRadius: 0
    }
  ]
}))

const chartOptions = {
  responsive: true,
  maintainAspectRatio: false,
  interaction: { mode: 'index' as const, intersect: false },
  plugins: {
    legend: { labels: { color: '#8b949e', font: { size: 11 } } },
    tooltip: {
      backgroundColor: '#161b22',
      borderColor: '#30363d',
      borderWidth: 1,
      titleColor: '#c9d1d9',
      bodyColor: '#8b949e'
    }
  },
  scales: {
    x: {
      grid: { color: 'rgba(48, 54, 61, 0.5)' },
      ticks: { color: '#8b949e', font: { size: 10 }, maxTicksLimit: 12 }
    },
    y: {
      grid: { color: 'rgba(48, 54, 61, 0.5)' },
      ticks: { color: '#8b949e', font: { size: 10 }, callback: (v: any) => `${v}ms` }
    }
  }
}
</script>

<template>
  <div class="latency-chart card">
    <h3 class="section-title">Latency Over Time</h3>
    <div class="chart-container">
      <Line v-if="records.length > 0" :data="chartData" :options="chartOptions" />
      <div v-else class="empty-chart">No latency data available</div>
    </div>
  </div>
</template>

<style scoped>
.chart-container {
  height: 300px;
  position: relative;
}

.empty-chart {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 100%;
  color: var(--text-muted);
}
</style>
