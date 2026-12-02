import { createRouter, createWebHashHistory } from 'vue-router'

const routes = [
  {
    path: '/login',
    name: 'login',
    component: () => import('@/views/Login.vue'),
    meta: { title: '登录' }
  },
  {
    path: '/',
    component: () => import('@/layouts/AdminLayout.vue'),
    redirect: '/dashboard',
    children: [
      {
        path: 'dashboard',
        name: 'dashboard',
        component: () => import('@/views/Dashboard.vue'),
        meta: { title: '数据概览', group: '概览', eyebrow: 'Overview' }
      },
      {
        path: 'orders',
        name: 'orders',
        component: () => import('@/views/OrderList.vue'),
        meta: { title: '订单管理', group: '业务运营', eyebrow: 'Orders' }
      },
      {
        path: 'guides/audit',
        name: 'guide-audit',
        component: () => import('@/views/GuideAudit.vue'),
        meta: { title: '地陪审核', group: '业务运营', eyebrow: 'Guide Review' }
      },
      {
        path: 'guides',
        name: 'guides',
        component: () => import('@/views/GuideList.vue'),
        meta: { title: '地陪管理', group: '业务运营', eyebrow: 'Guides' }
      },
      {
        path: 'goods',
        name: 'goods',
        component: () => import('@/views/GoodsList.vue'),
        meta: { title: '服务商品', group: '业务运营', eyebrow: 'Services' }
      },
      {
        path: 'coupons',
        name: 'coupons',
        component: () => import('@/views/CouponList.vue'),
        meta: { title: '优惠券管理', group: '业务运营', eyebrow: 'Coupon' }
      },
      {
        path: 'reviews',
        name: 'reviews',
        component: () => import('@/views/ReviewList.vue'),
        meta: { title: '评价管理', group: '业务运营', eyebrow: 'Reviews' }
      },
      {
        path: 'feedback',
        name: 'feedback',
        component: () => import('@/views/FeedbackList.vue'),
        meta: { title: '客服工单', group: '业务运营', eyebrow: 'Support' }
      },
      {
        path: 'community',
        name: 'community',
        component: () => import('@/views/CommunityList.vue'),
        meta: { title: '社区内容', group: '业务运营', eyebrow: 'Community' }
      },
      {
        path: 'users',
        name: 'users',
        component: () => import('@/views/UserList.vue'),
        meta: { title: '用户管理', group: '业务运营', eyebrow: 'Users' }
      },
      {
        path: 'finance/withdrawals',
        name: 'withdrawals',
        component: () => import('@/views/WithdrawList.vue'),
        meta: { title: '提现审核', group: '财务中心', eyebrow: 'Settlement' }
      },
      {
        path: 'finance/refunds',
        name: 'refunds',
        component: () => import('@/views/RefundList.vue'),
        meta: { title: '退款管理', group: '财务中心', eyebrow: 'Refund' }
      },
      {
        path: 'finance/flows',
        name: 'flows',
        component: () => import('@/views/FlowList.vue'),
        meta: { title: '资金流水', group: '财务中心', eyebrow: 'Transactions' }
      },
      {
        path: 'cities',
        name: 'cities',
        component: () => import('@/views/CityList.vue'),
        meta: { title: '城市运营', group: '平台配置', eyebrow: 'Cities' }
      },
      {
        path: 'settings',
        name: 'settings',
        component: () => import('@/views/Settings.vue'),
        meta: { title: '系统设置', group: '平台配置', eyebrow: 'Settings' }
      },
      {
        path: 'logs',
        name: 'audit-logs',
        component: () => import('@/views/AuditLog.vue'),
        meta: { title: '审计日志', group: '平台配置', eyebrow: 'Audit' }
      },
      {
        path: 'accounts',
        name: 'accounts',
        component: () => import('@/views/Accounts.vue'),
        meta: { title: '管理员账号', group: '平台配置', eyebrow: 'Team' }
      }
    ]
  },
  { path: '/:pathMatch(.*)*', redirect: '/dashboard' }
]

const router = createRouter({
  history: createWebHashHistory(),
  routes,
  scrollBehavior: () => ({ top: 0 })
})

router.afterEach((to) => {
  document.title = to.meta?.title ? `${to.meta.title} · 旅伴运营中台` : '旅伴 · 运营中台'
})

export default router
