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
  Legend
} from 'chart.js'
import type { MetricPoint } from '@/types'
import { format } from 'date-fns'

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend)

const props = defineProps<{
  datasets: Array<{ label: string; data: MetricPoint[] }>
}>()

const colors = ['#58a6ff', '#3fb950', '#f85149', '#d29922', '#bc8cff', '#f0883e']

const chartData = computed(() => {
  const allTimestamps = new Set<string>()
  props.datasets.forEach(ds => ds.data.forEach(p => allTimestamps.add(p.timestamp)))
  const sorted = Array.from(allTimestamps).sort()

  return {
    labels: sorted.map(ts => format(new Date(ts), 'HH:mm')),
    datasets: props.datasets.map((ds, i) => {
      const valueMap = new Map(ds.data.map(p => [p.timestamp, p.value]))
      return {
        label: ds.label,
        data: sorted.map(ts => valueMap.get(ts) ?? null),
        borderColor: colors[i % colors.length],
        tension: 0.3,
        pointRadius: 0,
        spanGaps: true
      }
    })
  }
})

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
  <div class="latency-compare card">
    <h3 class="section-title">Latency Comparison</h3>
    <div class="chart-container">
      <Line v-if="datasets.length > 0" :data="chartData" :options="chartOptions" />
      <div v-else class="empty-chart">Select hosts to compare latency</div>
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
