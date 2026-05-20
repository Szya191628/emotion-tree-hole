import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const routes = [
  {
    path: '/',
    redirect: '/login'
  },
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/Login.vue')
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('../views/Register.vue')
  },
  // 男生端路由
  {
    path: '/partner',
    name: 'PartnerHome',
    component: () => import('../views/boyfriend/PartnerHome.vue'),
    meta: { requiresAuth: true, role: 'boyfriend' }
  },
  {
    path: '/partner/sessions/:sessionId',
    name: 'PartnerSessionDetail',
    component: () => import('../views/boyfriend/PartnerSessionDetail.vue'),
    meta: { requiresAuth: true, role: 'boyfriend' }
  },
  // 女生端路由（预留）
  {
    path: '/girl',
    name: 'GirlHome',
    component: () => import('../views/girlfriend/GirlHome.vue'),
    meta: { requiresAuth: true, role: 'girlfriend' }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 路由守卫
router.beforeEach((to, from, next) => {
  const authStore = useAuthStore()

  // 需要登录的页面
  if (to.meta.requiresAuth && !authStore.isLoggedIn) {
    next('/login')
    return
  }

  // 角色权限检查
  if (to.meta.role) {
    if (to.meta.role === 'boyfriend' && !authStore.isBoy) {
      next('/login')
      return
    }
    if (to.meta.role === 'girlfriend' && !authStore.isGirl) {
      next('/login')
      return
    }
  }

  next()
})

export default router
