<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAlertsStore } from '@/stores/alerts'

const router = useRouter()
const alertsStore = useAlertsStore()

const activeAlertCount = computed(() => alertsStore.activeAlerts.length)

const navItems = [
  { path: '/', label: 'Dashboard', icon: 'grid' },
  { path: '/hosts', label: 'Hosts', icon: 'server' },
  { path: '/probes', label: 'Probes', icon: 'activity' },
  { path: '/latency', label: 'Latency', icon: 'clock' },
  { path: '/traceroute', label: 'Traceroute', icon: 'navigation' },
  { path: '/alerts', label: 'Alerts', icon: 'bell' },
  { path: '/ssl', label: 'SSL Monitor', icon: 'shield' },
  { path: '/topology', label: 'Topology', icon: 'share-2' }
]

function navigate(path: string) {
  router.push(path)
}

onMounted(() => {
  alertsStore.fetchActiveAlerts()
})
</script>

<template>
  <div class="app-layout">
    <aside class="sidebar">
      <div class="sidebar-header">
        <h1 class="logo">NetProbe</h1>
        <span class="logo-sub">Network Monitor</span>
      </div>
      <nav class="sidebar-nav">
        <button
          v-for="item in navItems"
          :key="item.path"
          class="nav-item"
          :class="{ active: $route.path === item.path }"
          @click="navigate(item.path)"
        >
          <span class="nav-icon">{{ item.icon.charAt(0).toUpperCase() }}</span>
          <span class="nav-label">{{ item.label }}</span>
          <span
            v-if="item.path === '/alerts' && activeAlertCount > 0"
            class="notification-badge"
          >
            {{ activeAlertCount }}
          </span>
        </button>
      </nav>
      <div class="sidebar-footer">
        <span class="version">v1.0.0</span>
      </div>
    </aside>
    <main class="main-content">
      <router-view />
    </main>
  </div>
</template>

<style scoped>
.app-layout {
  display: grid;
  grid-template-columns: 240px 1fr;
  min-height: 100vh;
  background: var(--bg-primary);
}

.sidebar {
  background: var(--bg-secondary);
  border-right: 1px solid var(--border-color);
  display: flex;
  flex-direction: column;
  position: fixed;
  top: 0;
  left: 0;
  bottom: 0;
  width: 240px;
  z-index: 100;
}

.sidebar-header {
  padding: 20px;
  border-bottom: 1px solid var(--border-color);
}

.logo {
  font-size: 20px;
  font-weight: 700;
  color: var(--accent-blue);
  margin: 0;
}

.logo-sub {
  font-size: 11px;
  color: var(--text-secondary);
  text-transform: uppercase;
  letter-spacing: 1px;
}

.sidebar-nav {
  flex: 1;
  padding: 12px 0;
  overflow-y: auto;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 12px;
  width: 100%;
  padding: 10px 20px;
  background: none;
  border: none;
  color: var(--text-secondary);
  font-size: 14px;
  cursor: pointer;
  transition: all 0.15s ease;
  position: relative;
  text-align: left;
}

.nav-item:hover {
  background: var(--bg-tertiary);
  color: var(--text-primary);
}

.nav-item.active {
  color: var(--accent-blue);
  background: rgba(88, 166, 255, 0.1);
  border-right: 2px solid var(--accent-blue);
}

.nav-icon {
  width: 20px;
  height: 20px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  font-weight: 600;
  background: var(--bg-tertiary);
  border-radius: 4px;
  flex-shrink: 0;
}

.nav-label {
  flex: 1;
}

.notification-badge {
  background: var(--accent-red);
  color: white;
  font-size: 11px;
  font-weight: 600;
  padding: 1px 6px;
  border-radius: 10px;
  min-width: 18px;
  text-align: center;
}

.sidebar-footer {
  padding: 16px 20px;
  border-top: 1px solid var(--border-color);
}

.version {
  font-size: 12px;
  color: var(--text-muted);
}

.main-content {
  margin-left: 240px;
  padding: 24px;
  min-height: 100vh;
}
</style>
