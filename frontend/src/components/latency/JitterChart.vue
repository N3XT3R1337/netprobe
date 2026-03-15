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
  Filler
} from 'chart.js'
import type { MetricPoint } from '@/types'
import { format } from 'date-fns'

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Filler)

const props = defineProps<{
  data: MetricPoint[]
}>()

const chartData = computed(() => ({
  labels: props.data.map(p => format(new Date(p.timestamp), 'HH:mm')),
  datasets: [
    {
      label: 'Jitter',
      data: props.data.map(p => p.value),
      borderColor: '#bc8cff',
      backgroundColor: 'rgba(188, 140, 255, 0.1)',
      fill: true,
      tension: 0.3,
      pointRadius: 1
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
  <div class="jitter-chart card">
    <h3 class="section-title">Jitter Over Time</h3>
    <div class="chart-container">
      <Line v-if="data.length > 0" :data="chartData" :options="chartOptions" />
      <div v-else class="empty-chart">No jitter data available</div>
    </div>
  </div>
</template>

<style scoped>
.chart-container {
  height: 240px;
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
