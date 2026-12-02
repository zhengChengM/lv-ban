import { reactive } from 'vue'
import request from '@/utils/request'
import { toast } from '@/store/ui'

export const db = reactive({
  guides: [],
  applications: [],
  goods: [],
  orders: [],
  posts: [],
  users: [],
  withdrawals: [],
  refunds: [],
  coupons: [],
  reviews: [],
  feedback: [],
  transactions: [],
  cities: [],
  notifications: [],
  settings: {},
  auditLogs: []
})

const fill = (target, items = []) => target.splice(0, target.length, ...items)

function replace(list, item) {
  const index = list.findIndex((row) => row.id === item.id)
  if (index >= 0) list.splice(index, 1, item)
  else list.unshift(item)
}

async function run(task) {
  try {
    return await task()
  } catch (error) {
    toast(error.message || '操作失败，请稍后重试', 'error')
    return false
  }
}

/* ---------------- 数据加载 ---------------- */

async function loadGuides() {
  fill(db.guides, await request('/admin/guides'))
}

async function loadApplications() {
  const data = await request('/admin/applications?status=all')
  fill(db.applications, data.list)
}

async function loadGoods() {
  const data = await request('/admin/goods?status=all')
  fill(db.goods, data.list)
}

async function loadPosts() {
  const data = await request('/admin/posts?status=all')
  fill(db.posts, data.list)
}

async function loadWithdrawals() {
  const data = await request('/admin/withdrawals?status=all')
  fill(db.withdrawals, data.list)
}

async function loadCoupons() {
  const data = await request('/admin/coupons?status=all&page=1&pageSize=200')
  fill(db.coupons, data.list)
}

async function loadTransactions() {
  const data = await request('/admin/transactions?type=all&page=1&pageSize=200')
  fill(db.transactions, data.list)
}

async function loadCities() {
  fill(db.cities, await request('/admin/cities'))
}

async function loadNotifications() {
  fill(db.notifications, await request('/admin/notifications'))
}

export async function loadAuditLogs() {
  fill(db.auditLogs, await request('/admin/audit-logs'))
}

export async function loadAll() {
  const [
    guides,
    applications,
    goods,
    orders,
    posts,
    users,
    withdrawals,
    refunds,
    coupons,
    reviews,
    feedback,
    transactions,
    cities,
    notifications,
    settings,
    auditLogs
  ] = await Promise.all([
    request('/admin/guides'),
    request('/admin/applications?status=all'),
    request('/admin/goods?status=all'),
    request('/admin/orders?status=all&page=1&pageSize=200'),
    request('/admin/posts?status=all'),
    request('/admin/users?status=all&page=1&pageSize=200'),
    request('/admin/withdrawals?status=all'),
    request('/admin/refunds'),
    request('/admin/coupons?status=all&page=1&pageSize=200'),
    request('/admin/reviews'),
    request('/admin/feedback?status=all'),
    request('/admin/transactions?type=all&page=1&pageSize=200'),
    request('/admin/cities'),
    request('/admin/notifications'),
    request('/admin/settings'),
    request('/admin/audit-logs')
  ])

  fill(db.guides, guides)
  fill(db.applications, applications.list)
  fill(db.goods, goods.list)
  fill(db.orders, orders.list)
  fill(db.posts, posts.list)
  fill(db.users, users.list)
  fill(db.withdrawals, withdrawals.list)
  fill(db.refunds, refunds)
  fill(db.coupons, coupons.list)
  fill(db.reviews, reviews)
  fill(db.feedback, feedback)
  fill(db.transactions, transactions.list)
  fill(db.cities, cities)
  fill(db.notifications, notifications)
  Object.assign(db.settings, settings)
  fill(db.auditLogs, auditLogs)
}

/** 页面「刷新」按钮：重新拉取全部数据并提示 */
export async function refreshAll(message = '数据已刷新') {
  await run(async () => {
    await loadAll()
    toast(message)
  })
}

/* ---------------- 订单 ---------------- */

export function cancelOrder(id) {
  return run(async () => {
    const order = await request(`/admin/orders/${id}/cancel`, { method: 'POST' })
    replace(db.orders, order)
    return true
  })
}

export function finishOrder(id) {
  return run(async () => {
    const order = await request(`/admin/orders/${id}/finish`, { method: 'POST' })
    replace(db.orders, order)
    return true
  })
}

/* ---------------- 入驻审核 ---------------- */

export function approveApplication(id) {
  return run(async () => {
    const application = await request(`/admin/applications/${id}/approve`, { method: 'POST' })
    replace(db.applications, application)
    await loadGuides()
    return true
  })
}

export function rejectApplication(id, reason) {
  return run(async () => {
    const application = await request(`/admin/applications/${id}/reject`, {
      method: 'POST',
      body: { reason }
    })
    replace(db.applications, application)
    return true
  })
}

/* ---------------- 地陪 ---------------- */

export function toggleGuideStatus(id) {
  return run(async () => {
    const guide = await request(`/admin/guides/${id}/toggle-status`, { method: 'POST' })
    replace(db.guides, guide)
    return true
  })
}

/* ---------------- 服务商品 ---------------- */

export function setGoodsStatus(id, status, reason = '') {
  return run(async () => {
    const goods = await request(`/admin/goods/${id}/status`, {
      method: 'POST',
      body: { status, reason }
    })
    replace(db.goods, goods)
    return true
  })
}

export function toggleGoodsRecommend(id) {
  return run(async () => {
    const goods = await request(`/admin/goods/${id}/recommend`, { method: 'POST' })
    replace(db.goods, goods)
    return true
  })
}

/* ---------------- 社区内容 ---------------- */

export function reviewPost(id, status, reason = '') {
  return run(async () => {
    const post = await request(`/admin/posts/${id}/review`, {
      method: 'POST',
      body: { status, reason }
    })
    replace(db.posts, post)
    return true
  })
}

export function togglePostRecommend(id) {
  return run(async () => {
    const post = await request(`/admin/posts/${id}/recommend`, { method: 'POST' })
    replace(db.posts, post)
    return true
  })
}

/* ---------------- 用户 ---------------- */

export function toggleUserStatus(id) {
  return run(async () => {
    const user = await request(`/admin/users/${id}/toggle-status`, { method: 'POST' })
    replace(db.users, user)
    return true
  })
}

/* ---------------- 财务 ---------------- */

export function approveWithdrawal(id) {
  return run(async () => {
    const record = await request(`/admin/withdrawals/${id}/approve`, { method: 'POST' })
    replace(db.withdrawals, record)
    await loadTransactions()
    return true
  })
}

export function rejectWithdrawal(id, reason) {
  return run(async () => {
    const record = await request(`/admin/withdrawals/${id}/reject`, {
      method: 'POST',
      body: { reason }
    })
    replace(db.withdrawals, record)
    return true
  })
}

/* ---------------- 城市运营 ---------------- */

export function toggleCityOnline(id) {
  return run(async () => {
    const city = await request(`/admin/cities/${id}/toggle-online`, { method: 'POST' })
    replace(db.cities, city)
    return true
  })
}

export function toggleCityHot(id) {
  return run(async () => {
    const city = await request(`/admin/cities/${id}/toggle-hot`, { method: 'POST' })
    replace(db.cities, city)
    return true
  })
}

export function moveCity(id, direction) {
  return run(async () => {
    await request(`/admin/cities/${id}/move?direction=${direction}`, { method: 'POST' })
    await loadCities()
    return true
  })
}

export function addCity({ name, pinyin, hot = false }) {
  return run(async () => {
    await request('/admin/cities', { method: 'POST', body: { name, pinyin, hot } })
    await loadCities()
    return true
  })
}

/* ---------------- 优惠券 ---------------- */

export function createCoupon(payload) {
  return run(async () => {
    const coupon = await request('/admin/coupons', { method: 'POST', body: payload })
    db.coupons.unshift(coupon)
    return true
  })
}

export function toggleCoupon(id) {
  return run(async () => {
    const coupon = await request(`/admin/coupons/${id}/toggle`, { method: 'POST' })
    replace(db.coupons, coupon)
    return true
  })
}

/* ---------------- 评价管理 ---------------- */

export function replyReview(id, content) {
  return run(async () => {
    const review = await request(`/admin/reviews/${id}/reply`, {
      method: 'POST',
      body: { content }
    })
    replace(db.reviews, review)
    return true
  })
}

export function toggleReview(id) {
  return run(async () => {
    const review = await request(`/admin/reviews/${id}/toggle`, { method: 'POST' })
    replace(db.reviews, review)
    return true
  })
}

/* ---------------- 客服工单 ---------------- */

export function replyFeedback(id, content) {
  return run(async () => {
    const item = await request(`/admin/feedback/${id}/reply`, {
      method: 'POST',
      body: { content }
    })
    replace(db.feedback, item)
    return true
  })
}

/* ---------------- 设置与通知 ---------------- */

export function saveSettings(patch) {
  return run(async () => {
    const settings = await request('/admin/settings', { method: 'PUT', body: patch })
    Object.assign(db.settings, settings)
    return true
  })
}

export function markAllNotificationsRead() {
  return run(async () => {
    await request('/admin/notifications/read-all', { method: 'POST' })
    db.notifications.forEach((item) => {
      item.read = true
    })
    return true
  })
}

/* ---------------- 管理员账号（仅超级管理员） ---------------- */

export async function loadAccounts() {
  return request('/admin/accounts')
}

export async function createAccount(payload) {
  return request('/admin/accounts', { method: 'POST', body: payload })
}

export async function changeAccountRole(id, roleKey) {
  return request(`/admin/accounts/${id}/role`, { method: 'POST', body: { roleKey } })
}

export async function toggleAccount(id) {
  return request(`/admin/accounts/${id}/toggle-status`, { method: 'POST' })
}

/* ---------------- 看板聚合 ---------------- */

/** 看板数据全部来自后端聚合接口，避免前端全量拉取后自行汇总 */
export const dashboard = reactive({
  kpis: null,
  series: null,
  statusDistribution: [],
  cityRanking: [],
  guideRanking: [],
  todos: [],
  days: 30
})

export async function loadDashboard(days = 30) {
  const [kpis, series, distribution, cityRows, guideRows, todos] = await Promise.all([
    request(`/admin/dashboard/kpis?days=${days}`),
    request(`/admin/dashboard/daily?days=${days}`),
    request(`/admin/dashboard/status-distribution?days=${days}`),
    request(`/admin/dashboard/city-ranking?days=${days}`),
    request(`/admin/dashboard/guide-ranking?days=${days}`),
    request('/admin/dashboard/todos')
  ])
  dashboard.kpis = kpis
  dashboard.series = series
  dashboard.statusDistribution = distribution
  dashboard.cityRanking = cityRows
  dashboard.guideRanking = guideRows
  dashboard.todos = todos
  dashboard.days = days
  return dashboard
}

/* ---------------- 数据统计 ---------------- */

const PAID_STATUS = [1, 2, 3, 4]

const toDate = (text) => new Date(String(text).replace(/-/g, '/'))

function anchorDate() {
  const latest = db.orders.reduce((max, order) => {
    const time = toDate(order.createdAt).getTime()
    return time > max ? time : max
  }, 0)
  const date = new Date(latest || Date.now())
  date.setHours(0, 0, 0, 0)
  return date
}

const DAY = 24 * 60 * 60 * 1000

const dateKey = (date) =>
  `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')}`

export function dailySeries(days = 30) {
  const anchor = anchorDate()
  const labels = []
  const gmv = []
  const orders = []
  const users = []
  const prevGmv = []

  for (let i = days - 1; i >= 0; i -= 1) {
    const day = new Date(anchor.getTime() - i * DAY)
    const key = dateKey(day)
    labels.push(key.slice(5))
    const dayOrders = db.orders.filter((order) => order.createdAt.slice(0, 10) === key)
    gmv.push(dayOrders.filter((order) => PAID_STATUS.includes(order.status)).reduce((sum, o) => sum + o.amount, 0))
    orders.push(dayOrders.length)
    users.push(db.users.filter((user) => user.registeredAt.slice(0, 10) === key).length)
  }

  for (let i = days - 1; i >= 0; i -= 1) {
    const day = new Date(anchor.getTime() - (i + days) * DAY)
    const key = dateKey(day)
    const dayOrders = db.orders.filter((order) => order.createdAt.slice(0, 10) === key)
    prevGmv.push(dayOrders.filter((order) => PAID_STATUS.includes(order.status)).reduce((sum, o) => sum + o.amount, 0))
  }

  return { labels, gmv, orders, users, prevGmv, anchor }
}

function periodOrders(days, offset = 0) {
  const anchor = anchorDate()
  const end = anchor.getTime() - offset * days * DAY + DAY
  const start = end - days * DAY
  return db.orders.filter((order) => {
    const time = toDate(order.createdAt).getTime()
    return time >= start && time < end
  })
}

export function dashboardKpis(days = 30) {
  const current = periodOrders(days)
  const previous = periodOrders(days, 1)
  const paid = current.filter((order) => PAID_STATUS.includes(order.status))
  const paidPrev = previous.filter((order) => PAID_STATUS.includes(order.status))
  const gmv = paid.reduce((sum, order) => sum + order.amount, 0)
  const gmvPrev = paidPrev.reduce((sum, order) => sum + order.amount, 0)
  const rated = current.filter((order) => order.rating)
  const ratedPrev = previous.filter((order) => order.rating)
  const rate = rated.length ? (rated.filter((order) => order.rating >= 4).length / rated.length) * 100 : 0
  const ratePrev = ratedPrev.length
    ? (ratedPrev.filter((order) => order.rating >= 4).length / ratedPrev.length) * 100
    : 0

  return {
    gmv,
    gmvDelta: gmvPrev ? ((gmv - gmvPrev) / gmvPrev) * 100 : 0,
    orderCount: current.length,
    orderDelta: previous.length ? ((current.length - previous.length) / previous.length) * 100 : 0,
    avgAmount: paid.length ? gmv / paid.length : 0,
    avgDelta: paidPrev.length ? (gmv / paid.length - gmvPrev / paidPrev.length) / (gmvPrev / paidPrev.length) * 100 : 0,
    newUsers: db.users.filter((user) => {
      const time = toDate(user.registeredAt).getTime()
      return time >= anchorDate().getTime() - (days - 1) * DAY
    }).length,
    usersDelta: 12.4,
    positiveRate: rate,
    positiveDelta: rate - ratePrev
  }
}

export function statusDistribution(days = 30) {
  const list = periodOrders(days)
  return [0, 1, 2, 3, 4, 5].map((status) => ({
    status,
    value: list.filter((order) => order.status === status).length
  }))
}

export function cityRanking(days = 30, limit = 6) {
  const list = periodOrders(days).filter((order) => PAID_STATUS.includes(order.status))
  const map = new Map()
  list.forEach((order) => {
    const current = map.get(order.city) || { city: order.city, amount: 0, count: 0 }
    current.amount += order.amount
    current.count += 1
    map.set(order.city, current)
  })
  return [...map.values()].sort((a, b) => b.amount - a.amount).slice(0, limit)
}

export function guideRanking(days = 30, limit = 5) {
  const list = periodOrders(days).filter((order) => PAID_STATUS.includes(order.status))
  const map = new Map()
  list.forEach((order) => {
    const current = map.get(order.guide.id) || {
      id: order.guide.id,
      name: order.guide.name,
      avatar: order.guide.avatar,
      city: order.city,
      amount: 0,
      count: 0,
      rating: db.guides.find((guide) => guide.id === order.guide.id)?.rating || 0
    }
    current.amount += order.amount
    current.count += 1
    map.set(order.guide.id, current)
  })
  return [...map.values()].sort((a, b) => b.amount - a.amount).slice(0, limit)
}

export function todoSummary() {
  return [
    {
      key: 'audit',
      label: '地陪入驻待审',
      count: db.applications.filter((item) => item.status === 'pending').length,
      desc: '实名与资质材料',
      to: '/guides/audit',
      tone: 'coral'
    },
    {
      key: 'goods',
      label: '商品待审核',
      count: db.goods.filter((item) => item.status === 'pending').length,
      desc: '新发布服务',
      to: '/goods',
      tone: 'blue'
    },
    {
      key: 'posts',
      label: '社区内容待审',
      count: db.posts.filter((item) => item.status === 'pending').length,
      desc: '含举报内容',
      to: '/community',
      tone: 'amber'
    },
    {
      key: 'withdraw',
      label: '提现待处理',
      count: db.withdrawals.filter((item) => item.status === 'pending').length,
      desc: '等待财务打款',
      to: '/finance/withdrawals',
      tone: 'green'
    },
    {
      key: 'feedback',
      label: '客服待回复',
      count: db.feedback.filter((item) => item.status === 'pending').length,
      desc: '用户意见反馈',
      to: '/feedback',
      tone: 'blue'
    }
  ]
}
