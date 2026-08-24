import { createRouter, createWebHistory } from 'vue-router'
import Layout from '../views/layout/Layout.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      component: Layout,
      redirect: '/dashboard',
      children: [
        { path: 'dashboard', name: 'Dashboard', component: () => import('../views/dashboard/Dashboard.vue') },
        { path: 'knowledge', name: 'Knowledge', component: () => import('../views/knowledge/Knowledge.vue') },
        { path: 'workorder', name: 'WorkOrder', component: () => import('../views/workorder/WorkOrder.vue') },
        { path: 'review', name: 'Review', component: () => import('../views/review/Review.vue') },
        { path: 'settings', name: 'Settings', component: () => import('../views/settings/Settings.vue') },
      ],
    },
  ],
})

export default router