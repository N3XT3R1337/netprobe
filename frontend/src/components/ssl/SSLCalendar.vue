<script setup lang="ts">
import { ref, computed } from 'vue'
import type { SSLCertificate } from '@/types'
import { format, startOfMonth, endOfMonth, eachDayOfInterval, getDay, isSameDay } from 'date-fns'

const props = defineProps<{
  certificates: SSLCertificate[]
}>()

const currentMonth = ref(new Date())

const daysInMonth = computed(() => {
  const start = startOfMonth(currentMonth.value)
  const end = endOfMonth(currentMonth.value)
  return eachDayOfInterval({ start, end })
})

const startDayOffset = computed(() => {
  return getDay(startOfMonth(currentMonth.value))
})

function getCertsForDay(day: Date): SSLCertificate[] {
  return props.certificates.filter(cert => {
    const expiry = new Date(cert.not_after)
    return isSameDay(expiry, day)
  })
}

function getDayClass(day: Date): string {
  const certs = getCertsForDay(day)
  if (certs.length === 0) return ''
  const minDays = Math.min(...certs.map(c => c.days_remaining))
  if (minDays <= 0) return 'day-expired'
  if (minDays <= 7) return 'day-critical'
  if (minDays <= 30) return 'day-warning'
  return 'day-ok'
}

function prevMonth() {
  const d = new Date(currentMonth.value)
  d.setMonth(d.getMonth() - 1)
  currentMonth.value = d
}

function nextMonth() {
  const d = new Date(currentMonth.value)
  d.setMonth(d.getMonth() + 1)
  currentMonth.value = d
}
</script>

<template>
  <div class="ssl-calendar card">
    <div class="calendar-header">
      <button class="btn btn-sm btn-ghost" @click="prevMonth">&lt;</button>
      <h3>{{ format(currentMonth, 'MMMM yyyy') }}</h3>
      <button class="btn btn-sm btn-ghost" @click="nextMonth">&gt;</button>
    </div>
    <div class="calendar-grid">
      <div class="cal-header-cell" v-for="d in ['Sun','Mon','Tue','Wed','Thu','Fri','Sat']" :key="d">{{ d }}</div>
      <div v-for="n in startDayOffset" :key="'pad-'+n" class="cal-cell empty"></div>
      <div
        v-for="day in daysInMonth"
        :key="day.toISOString()"
        class="cal-cell"
        :class="getDayClass(day)"
        :title="getCertsForDay(day).map(c => c.hostname).join(', ')"
      >
        <span class="day-number">{{ day.getDate() }}</span>
        <div v-if="getCertsForDay(day).length > 0" class="cert-dot-count">
          {{ getCertsForDay(day).length }}
        </div>
      </div>
    </div>
    <div class="calendar-legend">
      <span class="legend-item"><span class="legend-swatch ok"></span>30+ days</span>
      <span class="legend-item"><span class="legend-swatch warning"></span>8-30 days</span>
      <span class="legend-item"><span class="legend-swatch critical"></span>1-7 days</span>
      <span class="legend-item"><span class="legend-swatch expired"></span>Expired</span>
    </div>
  </div>
</template>

<style scoped>
.calendar-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 16px;
}

.calendar-header h3 {
  margin: 0;
}

.calendar-grid {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  gap: 2px;
}

.cal-header-cell {
  padding: 6px;
  text-align: center;
  font-size: 11px;
  font-weight: 600;
  color: var(--text-muted);
  text-transform: uppercase;
}

.cal-cell {
  padding: 8px;
  text-align: center;
  border-radius: 4px;
  min-height: 40px;
  position: relative;
  background: var(--bg-primary);
}

.cal-cell.empty {
  background: transparent;
}

.day-number {
  font-size: 13px;
  color: var(--text-secondary);
}

.day-ok { background: rgba(63, 185, 80, 0.1); }
.day-warning { background: rgba(210, 153, 34, 0.15); }
.day-critical { background: rgba(248, 81, 73, 0.15); }
.day-expired { background: rgba(248, 81, 73, 0.25); }

.day-ok .day-number { color: var(--accent-green); }
.day-warning .day-number { color: var(--accent-yellow); }
.day-critical .day-number { color: var(--accent-red); }
.day-expired .day-number { color: var(--accent-red); font-weight: 700; }

.cert-dot-count {
  font-size: 10px;
  font-weight: 700;
  margin-top: 2px;
  color: var(--text-muted);
}

.calendar-legend {
  display: flex;
  gap: 16px;
  margin-top: 12px;
  font-size: 12px;
  color: var(--text-secondary);
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 4px;
}

.legend-swatch {
  width: 12px;
  height: 12px;
  border-radius: 2px;
}

.legend-swatch.ok { background: rgba(63, 185, 80, 0.4); }
.legend-swatch.warning { background: rgba(210, 153, 34, 0.4); }
.legend-swatch.critical { background: rgba(248, 81, 73, 0.4); }
.legend-swatch.expired { background: rgba(248, 81, 73, 0.7); }
</style>
