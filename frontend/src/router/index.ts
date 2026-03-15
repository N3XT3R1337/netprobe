import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      name: 'dashboard',
      component: () => import('@/views/DashboardView.vue')
    },
    {
      path: '/hosts',
      name: 'hosts',
      component: () => import('@/views/HostListView.vue')
    },
    {
      path: '/hosts/:id',
      name: 'host-detail',
      component: () => import('@/views/HostDetailView.vue'),
      props: true
    },
    {
      path: '/probes',
      name: 'probes',
      component: () => import('@/views/ProbeView.vue')
    },
    {
      path: '/latency',
      name: 'latency',
      component: () => import('@/views/LatencyView.vue')
    },
    {
      path: '/traceroute',
      name: 'traceroute',
      component: () => import('@/views/TracerouteViewPage.vue')
    },
    {
      path: '/alerts',
      name: 'alerts',
      component: () => import('@/views/AlertView.vue')
    },
    {
      path: '/alerts/rules',
      name: 'alert-rules',
      component: () => import('@/views/AlertRulesView.vue')
    },
    {
      path: '/ssl',
      name: 'ssl',
      component: () => import('@/views/SSLView.vue')
    },
    {
      path: '/topology',
      name: 'topology',
      component: () => import('@/views/TopologyViewPage.vue')
    }
  ]
})

export default router
