<template>
  <div class="shell">
    <div v-if="isMobile && mobileOpen" class="nav-mask" @click="mobileOpen = false" />

    <aside class="sidebar" :class="{ 'is-collapsed': collapsed && !isMobile, 'is-open': mobileOpen }">
      <div class="brand">
        <div class="brand__mark">
          <UiIcon name="compass" :size="21" color="#ffffff" :stroke-width="1.8" />
        </div>
        <div v-if="!isCollapsed" class="brand__text">
          <p class="brand__name">旅伴</p>
          <p class="brand__en">LVBAN · OPS</p>
        </div>
      </div>

      <nav class="nav">
        <div v-for="group in navGroups" :key="group.title" class="nav-group">
          <p v-if="!isCollapsed" class="nav-group__title">{{ group.title }}</p>
          <router-link
            v-for="item in group.items"
            :key="item.to"
            :to="item.to"
            class="nav-item"
            :class="{ 'is-active': isActive(item.to) }"
            :title="isCollapsed ? item.label : ''"
            @click="mobileOpen = false"
          >
            <UiIcon :name="item.icon" :size="18" :stroke-width="1.65" class="nav-item__icon" />
            <span v-if="!isCollapsed" class="nav-item__label">{{ item.label }}</span>
            <span v-if="!isCollapsed && badgeOf(item.key)" class="nav-item__badge">{{ badgeOf(item.key) }}</span>
          </router-link>
        </div>
      </nav>

      <div v-if="!isCollapsed" class="side-todo" @click="goTodo">
        <div class="side-todo__top">
          <span class="side-todo__icon"><UiIcon name="sparkle" :size="14" color="#c64a2a" /></span>
          <span class="side-todo__label">今日待办</span>
          <span class="side-todo__count num">{{ todoTotal }}</span>
        </div>
        <p class="side-todo__desc">{{ todoHint }}</p>
      </div>

      <div class="side-foot">
        <div class="side-user">
          <UiAvatar :src="session.admin.avatar" :name="session.admin.name" :size="34" />
          <div v-if="!isCollapsed" class="side-user__info">
            <p class="side-user__name">{{ session.admin.name }}</p>
            <p class="side-user__role">{{ session.admin.role }}</p>
          </div>
          <button v-if="!isCollapsed" class="side-user__logout" title="退出登录" @click="handleLogout">
            <UiIcon name="logout" :size="17" color="#8c847a" />
          </button>
        </div>
        <button v-if="!isMobile" class="collapse-btn" @click="collapsed = !collapsed">
          <UiIcon :name="collapsed ? 'chevron-right' : 'chevron-left'" :size="15" color="#8c847a" />
          <span v-if="!collapsed">收起侧栏</span>
        </button>
      </div>
    </aside>

    <div class="main">
      <header class="topbar">
        <div class="topbar__left">
          <button v-if="isMobile" class="icon-btn" @click="mobileOpen = true">
            <UiIcon name="menu" :size="19" />
          </button>
          <div class="crumbs">
            <span class="crumbs__root">旅伴运营中台</span>
            <UiIcon name="chevron-right" :size="12" color="#c9bfb1" />
            <span>{{ route.meta.group || '概览' }}</span>
            <UiIcon name="chevron-right" :size="12" color="#c9bfb1" />
            <span class="crumbs__current">{{ route.meta.title }}</span>
          </div>
        </div>
        <div class="topbar__right">
          <div class="topbar__date">
            <UiIcon name="calendar" :size="14" color="#b7afa4" />
            <span>{{ todayLabel }}</span>
          </div>
          <div class="topbar__divider" />
          <div ref="notifyRef" class="notify">
            <button class="icon-btn" :class="{ 'has-dot': unreadCount > 0 }" @click="notifyOpen = !notifyOpen">
              <UiIcon name="bell" :size="19" />
              <span v-if="unreadCount" class="icon-btn__dot" />
            </button>
            <Transition name="pop">
              <div v-if="notifyOpen" class="notify-panel">
                <div class="notify-panel__head">
                  <p class="notify-panel__title">通知</p>
                  <button class="link-btn" @click="readAll">全部已读</button>
                </div>
                <div class="notify-list">
                  <button
                    v-for="item in db.notifications"
                    :key="item.id"
                    class="notify-item"
                    :class="{ 'is-unread': !item.read }"
                    @click="goNotification(item)"
                  >
                    <span class="notify-item__icon" :class="`is-${item.type}`">
                      <UiIcon :name="notifyIcon(item.type)" :size="15" />
                    </span>
                    <span class="notify-item__body">
                      <span class="notify-item__title">{{ item.title }}</span>
                      <span class="notify-item__desc">{{ item.desc }}</span>
                      <span class="notify-item__time">{{ timeAgo(item.time) }}</span>
                    </span>
                    <span v-if="!item.read" class="notify-item__dot" />
                  </button>
                </div>
              </div>
            </Transition>
          </div>
          <div ref="userRef" class="user-chip">
            <button class="user-chip__btn" @click="userMenuOpen = !userMenuOpen">
              <UiAvatar :src="session.admin.avatar" :name="session.admin.name" :size="30" />
              <span class="user-chip__name">{{ session.admin.name }}</span>
              <UiIcon name="chevron-down" :size="13" color="#b7afa4" />
            </button>
            <Transition name="pop">
              <div v-if="userMenuOpen" class="user-menu">
                <div class="user-menu__head">
                  <p class="user-menu__name">{{ session.admin.name }}</p>
                  <p class="user-menu__role">{{ session.admin.role }}</p>
                </div>
                <button class="user-menu__item" @click="router.push('/settings')">
                  <UiIcon name="settings" :size="15" />系统设置
                </button>
                <button class="user-menu__item is-danger" @click="handleLogout">
                  <UiIcon name="logout" :size="15" />退出登录
                </button>
              </div>
            </Transition>
          </div>
        </div>
      </header>

      <main class="content">
        <router-view v-if="ready" v-slot="{ Component }">
          <Transition name="route-fade" mode="out-in">
            <component :is="Component" :key="route.path" />
          </Transition>
        </router-view>
      </main>
    </div>
  </div>
</template>

<script setup>
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import UiIcon from '@/components/ui/UiIcon.vue'
import UiAvatar from '@/components/ui/UiAvatar.vue'
import { db, loadAll, markAllNotificationsRead, todoSummary } from '@/store/admin'
import { session, logout, loadMe } from '@/store/session'
import { confirmAction, toast } from '@/store/ui'
import { timeAgo } from '@/utils/format'

const route = useRoute()
const router = useRouter()

const ready = ref(false)
const collapsed = ref(false)
const mobileOpen = ref(false)
const isMobile = ref(window.innerWidth < 1080)
const notifyOpen = ref(false)
const userMenuOpen = ref(false)
const notifyRef = ref(null)
const userRef = ref(null)

const navGroups = [
  {
    title: '概览',
    items: [{ to: '/dashboard', label: '数据概览', icon: 'dashboard', key: 'dashboard' }]
  },
  {
    title: '业务运营',
    items: [
      { to: '/orders', label: '订单管理', icon: 'receipt', key: 'orders' },
      { to: '/guides/audit', label: '地陪审核', icon: 'shield', key: 'audit' },
      { to: '/guides', label: '地陪管理', icon: 'users', key: 'guides' },
      { to: '/goods', label: '服务商品', icon: 'bag', key: 'goods' },
      { to: '/coupons', label: '优惠券管理', icon: 'gift', key: 'coupons' },
      { to: '/reviews', label: '评价管理', icon: 'star', key: 'reviews' },
      { to: '/community', label: '社区内容', icon: 'message', key: 'posts' },
      { to: '/users', label: '用户管理', icon: 'user', key: 'users' },
      { to: '/feedback', label: '客服工单', icon: 'bell', key: 'feedback' }
    ]
  },
  {
    title: '财务中心',
    items: [
      { to: '/finance/withdrawals', label: '提现审核', icon: 'wallet', key: 'withdraw' },
      { to: '/finance/refunds', label: '退款管理', icon: 'refresh', key: 'refunds' },
      { to: '/finance/flows', label: '资金流水', icon: 'chart', key: 'flows' }
    ]
  },
  {
    title: '平台配置',
    items: [
      { to: '/cities', label: '城市运营', icon: 'globe', key: 'cities' },
      { to: '/settings', label: '系统设置', icon: 'settings', key: 'settings' },
      { to: '/accounts', label: '管理员账号', icon: 'users', key: 'accounts' },
      { to: '/logs', label: '审计日志', icon: 'shield', key: 'logs' }
    ]
  }
]

const isCollapsed = computed(() => collapsed.value && !isMobile.value)

const badges = computed(() => {
  const map = {}
  todoSummary().forEach((item) => {
    map[item.key] = item.count
  })
  map.posts = db.posts.filter((item) => item.status === 'pending').length
  return map
})

const todoTotal = computed(() => todoSummary().reduce((sum, item) => sum + item.count, 0))
const todoHint = computed(() => {
  const list = todoSummary().filter((item) => item.count > 0)
  return list.length ? `${list[0].label} ${list[0].count} 项，等待处理` : '今天的任务都处理完啦'
})

const unreadCount = computed(() => db.notifications.filter((item) => !item.read).length)

const todayLabel = computed(() => {
  const date = new Date()
  const week = ['周日', '周一', '周二', '周三', '周四', '周五', '周六'][date.getDay()]
  return `${date.getFullYear()} 年 ${date.getMonth() + 1} 月 ${date.getDate()} 日 · ${week}`
})

function badgeOf(key) {
  return badges.value[key] || 0
}

function isActive(to) {
  if (to === '/guides/audit') return route.path === to
  if (to === '/guides') return route.path === '/guides'
  return route.path === to || route.path.startsWith(`${to}/`)
}

function notifyIcon(type) {
  return { audit: 'shield', finance: 'wallet', content: 'message' }[type] || 'info'
}

function goNotification(item) {
  item.read = true
  notifyOpen.value = false
  if (item.link) router.push(item.link)
}

function readAll() {
  markAllNotificationsRead()
  toast('已全部标记为已读')
}

function goTodo() {
  const first = todoSummary().find((item) => item.count > 0)
  router.push(first ? first.to : '/dashboard')
}

async function handleLogout() {
  const ok = await confirmAction({
    title: '退出登录',
    content: '退出后需要重新登录运营中台，确定要退出吗？',
    confirmText: '退出登录',
    tone: 'danger'
  })
  if (!ok) return
  logout()
  router.push('/login')
}

function onClickOutside(event) {
  if (notifyRef.value && !notifyRef.value.contains(event.target)) notifyOpen.value = false
  if (userRef.value && !userRef.value.contains(event.target)) userMenuOpen.value = false
}

function onResize() {
  isMobile.value = window.innerWidth < 1080
  if (!isMobile.value) mobileOpen.value = false
}

watch(
  () => route.path,
  () => {
    notifyOpen.value = false
    userMenuOpen.value = false
    mobileOpen.value = false
  }
)

onMounted(async () => {
  document.addEventListener('click', onClickOutside)
  window.addEventListener('resize', onResize)
  if (!session.token) {
    router.replace('/login')
    return
  }
  try {
    await loadMe()
    await loadAll()
  } catch (error) {
    toast(error.message || '数据加载失败，请稍后重试', 'error')
  } finally {
    ready.value = true
  }
})

onBeforeUnmount(() => {
  document.removeEventListener('click', onClickOutside)
  window.removeEventListener('resize', onResize)
})
</script>

<style scoped>
.shell {
  display: flex;
  height: 100vh;
  overflow: hidden;
  background: var(--bg);
}

/* ---------------- 侧栏 ---------------- */

.sidebar {
  width: var(--sidebar-w);
  flex-shrink: 0;
  display: flex;
  flex-direction: column;
  background: var(--sidebar);
  border-right: 1px solid var(--line);
  transition: width 0.24s cubic-bezier(0.3, 0.9, 0.4, 1);
  z-index: 60;
}

.sidebar.is-collapsed {
  width: var(--sidebar-w-collapsed);
}

.brand {
  display: flex;
  align-items: center;
  gap: 11px;
  height: var(--header-h);
  padding: 0 20px;
  flex-shrink: 0;
}

.is-collapsed .brand {
  padding: 0;
  justify-content: center;
}

.brand__mark {
  width: 36px;
  height: 36px;
  border-radius: 11px;
  background: var(--brand-gradient);
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 8px 18px -8px rgba(200, 74, 42, 0.85);
  flex-shrink: 0;
}

.brand__name {
  font-size: 16px;
  font-weight: 600;
  letter-spacing: 0.08em;
  line-height: 1.2;
}

.brand__en {
  font-size: 8.5px;
  letter-spacing: 0.16em;
  color: var(--faint);
  margin-top: 1px;
}

.nav {
  flex: 1;
  overflow-y: auto;
  padding: 6px 10px 12px;
}

.is-collapsed .nav {
  padding: 6px 12px 12px;
}

.nav-group {
  margin-bottom: 14px;
}

.nav-group__title {
  padding: 10px 12px 6px;
  font-size: 9.5px;
  font-weight: 600;
  letter-spacing: 0.18em;
  color: var(--faint);
  text-transform: uppercase;
}

.nav-item {
  position: relative;
  display: flex;
  align-items: center;
  gap: 10px;
  height: 40px;
  padding: 0 12px;
  margin-bottom: 2px;
  border-radius: 10px;
  color: var(--ink-2);
  font-size: 13px;
  transition: background-color 0.16s ease, color 0.16s ease;
}

.is-collapsed .nav-item {
  justify-content: center;
  padding: 0;
}

.nav-item:hover {
  background: var(--surface-alt);
  color: var(--ink);
}

.nav-item.is-active {
  background: var(--brand-soft);
  color: var(--brand-deep);
  font-weight: 600;
}

.nav-item.is-active::before {
  content: '';
  position: absolute;
  left: -10px;
  top: 9px;
  bottom: 9px;
  width: 3px;
  border-radius: 0 3px 3px 0;
  background: var(--brand);
}

.is-collapsed .nav-item.is-active::before {
  left: -12px;
}

.nav-item__icon {
  flex-shrink: 0;
}

.nav-item__badge {
  margin-left: auto;
  min-width: 19px;
  height: 18px;
  padding: 0 6px;
  border-radius: 999px;
  background: #efe9e1;
  color: var(--muted);
  font-size: 10.5px;
  font-weight: 600;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.nav-item.is-active .nav-item__badge {
  background: #fff;
  color: var(--brand-deep);
}

.side-todo {
  margin: 4px 14px 12px;
  padding: 12px 13px;
  border-radius: 13px;
  background: linear-gradient(150deg, #fdf1e8 0%, #fbe6da 100%);
  border: 1px solid #f7ddcd;
  cursor: pointer;
  transition: transform 0.16s ease, box-shadow 0.16s ease;
}

.side-todo:hover {
  transform: translateY(-1px);
  box-shadow: 0 10px 24px -16px rgba(200, 74, 42, 0.7);
}

.side-todo__top {
  display: flex;
  align-items: center;
  gap: 6px;
}

.side-todo__icon {
  display: flex;
}

.side-todo__label {
  font-size: 11.5px;
  font-weight: 600;
  color: #a34e2f;
  letter-spacing: 0.03em;
}

.side-todo__count {
  margin-left: auto;
  font-size: 17px;
  font-weight: 600;
  color: var(--brand-deep);
  line-height: 1;
}

.side-todo__desc {
  margin-top: 4px;
  font-size: 10.5px;
  color: #b0765c;
  line-height: 1.5;
}

.side-foot {
  padding: 12px;
  border-top: 1px solid var(--line);
  flex-shrink: 0;
}

.side-user {
  display: flex;
  align-items: center;
  gap: 9px;
  padding: 2px 4px 10px;
}

.is-collapsed .side-user {
  justify-content: center;
  padding: 2px 0 10px;
}

.side-user__info {
  min-width: 0;
}

.side-user__name {
  font-size: 12.5px;
  font-weight: 600;
  line-height: 1.3;
}

.side-user__role {
  font-size: 10.5px;
  color: var(--faint);
}

.side-user__logout {
  margin-left: auto;
  width: 28px;
  height: 28px;
  border-radius: 8px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.side-user__logout:hover {
  background: var(--surface-alt);
}

.collapse-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 5px;
  width: 100%;
  height: 30px;
  border-radius: 8px;
  color: var(--faint);
  font-size: 11px;
  border: 1px dashed var(--line-strong);
  transition: all 0.16s ease;
}

.collapse-btn:hover {
  color: var(--muted);
  background: var(--surface-alt);
}

/* ---------------- 主区域 ---------------- */

.main {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
}

.topbar {
  height: var(--header-h);
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 0 26px;
  background: rgba(255, 253, 250, 0.82);
  border-bottom: 1px solid var(--line);
  backdrop-filter: saturate(180%) blur(10px);
  z-index: 30;
}

.topbar__left,
.topbar__right {
  display: flex;
  align-items: center;
  gap: 12px;
}

.crumbs {
  display: flex;
  align-items: center;
  gap: 7px;
  font-size: 12px;
  color: var(--muted);
}

.crumbs__root {
  color: var(--faint);
}

.crumbs__current {
  color: var(--ink);
  font-weight: 500;
}

.topbar__date {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 11.5px;
  color: var(--muted);
  white-space: nowrap;
}

.topbar__divider {
  width: 1px;
  height: 18px;
  background: var(--line-strong);
}

.icon-btn {
  position: relative;
  width: 34px;
  height: 34px;
  border-radius: 9px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  color: var(--ink-2);
  transition: background-color 0.16s ease;
}

.icon-btn:hover {
  background: var(--surface-alt);
}

.icon-btn__dot {
  position: absolute;
  top: 7px;
  right: 8px;
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--brand);
  box-shadow: 0 0 0 2px #fff;
}

.notify {
  position: relative;
}

.notify-panel {
  position: absolute;
  top: 46px;
  right: -8px;
  width: 336px;
  background: #fff;
  border: 1px solid var(--line);
  border-radius: 16px;
  box-shadow: var(--shadow-pop);
  overflow: hidden;
  z-index: 80;
}

.notify-panel__head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 14px 16px 10px;
}

.notify-panel__title {
  font-size: 13px;
  font-weight: 600;
}

.link-btn {
  font-size: 11.5px;
  color: var(--brand);
}

.link-btn:hover {
  text-decoration: underline;
}

.notify-list {
  max-height: 340px;
  overflow-y: auto;
  padding: 0 6px 8px;
}

.notify-item {
  width: 100%;
  display: flex;
  gap: 10px;
  padding: 10px;
  border-radius: 10px;
  text-align: left;
  transition: background-color 0.15s ease;
}

.notify-item:hover {
  background: var(--surface-alt);
}

.notify-item__icon {
  width: 30px;
  height: 30px;
  border-radius: 9px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.notify-item__icon.is-audit {
  background: var(--brand-soft);
  color: var(--brand-deep);
}

.notify-item__icon.is-finance {
  background: var(--success-soft);
  color: #237a52;
}

.notify-item__icon.is-content {
  background: var(--warning-soft);
  color: #9c6d0f;
}

.notify-item__body {
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 0;
  flex: 1;
}

.notify-item__title {
  font-size: 12.5px;
  font-weight: 500;
  color: var(--ink);
}

.notify-item__desc {
  font-size: 11px;
  color: var(--muted);
  line-height: 1.5;
}

.notify-item__time {
  font-size: 10px;
  color: var(--faint);
  margin-top: 2px;
}

.notify-item__dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--brand);
  margin-top: 5px;
  flex-shrink: 0;
}

.user-chip {
  position: relative;
}

.user-chip__btn {
  display: flex;
  align-items: center;
  gap: 8px;
  height: 38px;
  padding: 0 8px 0 5px;
  border-radius: 10px;
  transition: background-color 0.16s ease;
}

.user-chip__btn:hover {
  background: var(--surface-alt);
}

.user-chip__name {
  font-size: 12.5px;
  font-weight: 500;
}

.user-menu {
  position: absolute;
  top: 46px;
  right: 0;
  width: 200px;
  padding: 6px;
  background: #fff;
  border: 1px solid var(--line);
  border-radius: 13px;
  box-shadow: var(--shadow-pop);
  z-index: 80;
}

.user-menu__head {
  padding: 9px 10px 10px;
  border-bottom: 1px solid var(--line-soft);
  margin-bottom: 5px;
}

.user-menu__name {
  font-size: 12.5px;
  font-weight: 600;
}

.user-menu__role {
  font-size: 10.5px;
  color: var(--faint);
}

.user-menu__item {
  width: 100%;
  display: flex;
  align-items: center;
  gap: 8px;
  height: 34px;
  padding: 0 10px;
  border-radius: 8px;
  font-size: 12px;
  color: var(--ink-2);
}

.user-menu__item:hover {
  background: var(--surface-alt);
}

.user-menu__item.is-danger {
  color: var(--danger);
}

.user-menu__item.is-danger:hover {
  background: var(--danger-soft);
}

.content {
  flex: 1;
  overflow-y: auto;
  padding: 26px 28px 44px;
  background: radial-gradient(1100px 380px at 22% -12%, #fdf1e6 0%, rgba(253, 241, 230, 0) 62%), var(--bg);
}

/* 通知/菜单弹出动画 */
.pop-enter-active,
.pop-leave-active {
  transition: opacity 0.16s ease, transform 0.16s ease;
  transform-origin: top right;
}

.pop-enter-from,
.pop-leave-to {
  opacity: 0;
  transform: translateY(-4px) scale(0.98);
}

.nav-mask {
  position: fixed;
  inset: 0;
  background: rgba(30, 24, 18, 0.35);
  z-index: 55;
}

@media (max-width: 1080px) {
  .sidebar {
    position: fixed;
    left: 0;
    top: 0;
    bottom: 0;
    transform: translateX(-100%);
    box-shadow: 20px 0 60px -30px rgba(40, 28, 16, 0.5);
  }

  .sidebar.is-open {
    transform: translateX(0);
  }

  .content {
    padding: 20px 18px 36px;
  }

  .topbar {
    padding: 0 16px;
  }

  .topbar__date {
    display: none;
  }

  .crumbs__root,
  .crumbs__root + svg {
    display: none;
  }
}

@media (max-width: 720px) {
  .user-chip__name {
    display: none;
  }

  .notify-panel {
    position: fixed;
    top: 62px;
    right: 12px;
    left: 12px;
    width: auto;
  }
}
</style>
