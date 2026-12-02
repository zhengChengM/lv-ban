<template>
  <div class="page-enter">
    <PageHeader eyebrow="Users" title="用户管理" desc="查看游客画像与消费行为，处理账号异常">
      <UiButton variant="secondary" @click="refreshAll('用户列表已刷新')">
        <template #icon><UiIcon name="refresh" :size="14" /></template>
        刷新
      </UiButton>
    </PageHeader>

    <section class="stat-grid">
      <article v-for="item in stats" :key="item.label" class="card stat">
        <span class="stat__icon" :style="{ background: item.bg, color: item.color }">
          <UiIcon :name="item.icon" :size="16" />
        </span>
        <div>
          <p class="stat__value num">{{ item.value }}</p>
          <p class="stat__label">{{ item.label }}</p>
        </div>
        <span class="stat__hint">{{ item.hint }}</span>
      </article>
    </section>

    <section class="card list-card">
      <div class="toolbar">
        <div class="search-input toolbar__search">
          <span class="search-icon"><UiIcon name="search" :size="14" /></span>
          <input v-model="keyword" class="input" placeholder="搜索昵称 / 手机号" />
        </div>
        <select v-model="city" class="select toolbar__select">
          <option value="all">全部城市</option>
          <option v-for="item in cityOptions" :key="item.id" :value="item.name">{{ item.name }}</option>
        </select>
        <select v-model="status" class="select toolbar__select">
          <option value="all">全部状态</option>
          <option value="normal">正常</option>
          <option value="disabled">已禁用</option>
        </select>
        <span class="toolbar__count">共 <b class="num">{{ filtered.length }}</b> 位用户</span>
      </div>

      <UiTable :columns="columns" :rows="pageRows" clickable empty-icon="users" @row-click="openDetail">
        <template #cell-name="{ row }">
          <div class="person">
            <UiAvatar :src="row.avatar" :name="row.name" :size="34" />
            <div class="person__body">
              <span class="person__name">{{ row.name }}</span>
              <span class="person__level">{{ row.level }}</span>
            </div>
          </div>
        </template>
        <template #cell-phone="{ row }">
          <span class="num">{{ maskPhone(row.phone) }}</span>
        </template>
        <template #cell-city="{ row }">
          <span class="city-cell"><UiIcon name="pin" :size="13" color="#b7afa4" />{{ row.city }}</span>
        </template>
        <template #cell-orderCount="{ row }">
          <span class="num">{{ row.orderCount }}</span>
        </template>
        <template #cell-spent="{ row }">
          <span class="num strong">{{ formatMoney(row.spent) }}</span>
        </template>
        <template #cell-registeredAt="{ row }">
          <span class="num muted">{{ row.registeredAt.slice(0, 10) }}</span>
        </template>
        <template #cell-status="{ row }">
          <UiTag :tone="row.status === 'normal' ? 'green' : 'red'" dot>
            {{ row.status === 'normal' ? '正常' : '已禁用' }}
          </UiTag>
        </template>
        <template #cell-actions="{ row }">
          <UiButton variant="ghost" size="sm" @click.stop="openDetail(row)">
            详情<UiIcon name="chevron-right" :size="12" />
          </UiButton>
        </template>
      </UiTable>

      <div class="table-foot">
        <UiPagination v-model:page="page" v-model:page-size="pageSize" :total="filtered.length" :page-sizes="[10, 20, 50]" />
      </div>
    </section>

    <UiDrawer v-model="drawerOpen" title="用户详情" eyebrow="User Profile" :subtitle="selected?.id" :width="520">
      <template v-if="selected">
        <div class="profile">
          <UiAvatar :src="selected.avatar" :name="selected.name" :size="56" ring />
          <div class="profile__body">
            <div class="profile__row">
              <h3>{{ selected.name }}</h3>
              <UiTag :tone="selected.status === 'normal' ? 'green' : 'red'" size="sm" dot>
                {{ selected.status === 'normal' ? '正常' : '已禁用' }}
              </UiTag>
            </div>
            <p class="profile__meta">{{ selected.level }} · {{ selected.city }} · {{ maskPhone(selected.phone) }}</p>
            <p class="profile__time">注册于 {{ selected.registeredAt }} · 最近活跃 {{ selected.lastActive }}</p>
          </div>
        </div>

        <div class="stats">
          <div><p class="stats__value num">{{ selected.orderCount }}</p><p class="stats__label">累计订单</p></div>
          <div><p class="stats__value num">{{ formatMoney(selected.spent) }}</p><p class="stats__label">累计消费</p></div>
          <div><p class="stats__value num">{{ selected.city }}</p><p class="stats__label">常驻城市</p></div>
        </div>

        <div class="block">
          <p class="block__title">最近订单</p>
          <ul class="orders">
            <li v-for="order in userOrders" :key="order.id" class="orders__item">
              <img :src="order.cover" :alt="order.title" />
              <div class="orders__body">
                <p class="orders__title">{{ order.title }}</p>
                <p class="orders__meta">{{ order.createdAt }} · {{ order.guide.name }}</p>
              </div>
              <span class="orders__amount num">{{ formatMoney(order.amount) }}</span>
            </li>
            <li v-if="!userOrders.length" class="orders__empty">暂无订单记录</li>
          </ul>
        </div>
      </template>

      <template #footer>
        <span class="foot-hint">禁用后用户将无法下单与发布内容</span>
        <UiButton
          :variant="selected?.status === 'normal' ? 'danger' : 'primary'"
          @click="toggleStatus"
        >{{ selected?.status === 'normal' ? '禁用账号' : '恢复账号' }}</UiButton>
      </template>
    </UiDrawer>
  </div>
</template>

<script setup>
import { computed, ref, watch } from 'vue'
import PageHeader from '@/components/ui/PageHeader.vue'
import UiButton from '@/components/ui/UiButton.vue'
import UiIcon from '@/components/ui/UiIcon.vue'
import UiTag from '@/components/ui/UiTag.vue'
import UiAvatar from '@/components/ui/UiAvatar.vue'
import UiTable from '@/components/ui/UiTable.vue'
import UiPagination from '@/components/ui/UiPagination.vue'
import UiDrawer from '@/components/ui/UiDrawer.vue'
import { db, refreshAll, toggleUserStatus } from '@/store/admin'
import { formatMoney, maskPhone } from '@/utils/format'
import { confirmAction, toast } from '@/store/ui'

const keyword = ref('')
const city = ref('all')
const status = ref('all')
const page = ref(1)
const pageSize = ref(10)
const drawerOpen = ref(false)
const selectedId = ref('')

const columns = [
  { key: 'name', title: '用户', width: 190 },
  { key: 'phone', title: '手机号', width: 130 },
  { key: 'city', title: '城市', width: 104 },
  { key: 'orderCount', title: '订单数', width: 84, align: 'right' },
  { key: 'spent', title: '累计消费', width: 118, align: 'right' },
  { key: 'registeredAt', title: '注册时间', width: 120 },
  { key: 'status', title: '状态', width: 90 },
  { key: 'actions', title: '操作', width: 84, align: 'right' }
]

const cityOptions = computed(() => db.cities.filter((item) => item.online))

const stats = computed(() => {
  const total = db.users.length
  const anchor = new Date()
  const monthNew = db.users.filter((user) => {
    const time = new Date(user.registeredAt.replace(/-/g, '/')).getTime()
    return anchor.getTime() - time < 30 * 24 * 60 * 60 * 1000
  }).length
  const active = db.users.filter((user) => user.status === 'normal' && user.orderCount > 8).length
  return [
    { label: '注册用户', value: total, hint: '平台累计', icon: 'users', bg: '#fdeee8', color: '#c64a2a' },
    { label: '本月新增', value: monthNew, hint: '近 30 天注册', icon: 'trending-up', bg: '#eaf6f0', color: '#237a52' },
    { label: '高活跃用户', value: active, hint: '累计下单 8 次以上', icon: 'star', bg: '#fcf2df', color: '#9c6d0f' }
  ]
})

const filtered = computed(() => {
  const text = keyword.value.trim()
  return db.users.filter((user) => {
    if (city.value !== 'all' && user.city !== city.value) return false
    if (status.value !== 'all' && user.status !== status.value) return false
    if (!text) return true
    return user.name.includes(text) || user.phone.includes(text)
  })
})

const pageRows = computed(() => filtered.value.slice((page.value - 1) * pageSize.value, page.value * pageSize.value))
const selected = computed(() => db.users.find((item) => item.id === selectedId.value) || null)
const userOrders = computed(() =>
  selected.value
    ? db.orders.filter((order) => order.tourist.name === selected.value.name).slice(0, 4)
    : []
)

watch([keyword, city, status], () => {
  page.value = 1
})

function openDetail(row) {
  selectedId.value = row.id
  drawerOpen.value = true
}

function toggleStatus() {
  if (!selected.value) return
  const isNormal = selected.value.status === 'normal'
  confirmAction({
    title: isNormal ? '禁用用户账号' : '恢复用户账号',
    content: isNormal
      ? `禁用后 ${selected.value.name} 将无法登录、下单或发布内容，确定继续吗？`
      : `确认恢复 ${selected.value.name} 的账号使用权限？`,
    confirmText: isNormal ? '确认禁用' : '恢复账号',
    tone: isNormal ? 'danger' : 'primary'
  }).then((ok) => {
    if (!ok || !selected.value) return
    toggleUserStatus(selected.value.id)
    toast(isNormal ? '账号已禁用' : '账号已恢复')
  })
}
</script>

<style scoped>
.stat-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 16px;
  margin-bottom: 16px;
}

.stat {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 15px 18px;
}

.stat__icon {
  width: 38px;
  height: 38px;
  border-radius: 11px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.stat__value {
  font-size: 22px;
  font-weight: 600;
  line-height: 1.2;
}

.stat__label {
  font-size: 11px;
  color: var(--muted);
}

.stat__hint {
  margin-left: auto;
  font-size: 10.5px;
  color: var(--faint);
}

.list-card {
  overflow: hidden;
}

.toolbar {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 16px 20px;
  flex-wrap: wrap;
}

.toolbar__search {
  width: 240px;
}

.toolbar__select {
  width: 122px;
}

.toolbar__count {
  margin-left: auto;
  font-size: 11.5px;
  color: var(--faint);
}

.toolbar__count b {
  color: var(--ink-2);
}

.person {
  display: flex;
  align-items: center;
  gap: 9px;
}

.person__body {
  display: flex;
  flex-direction: column;
  line-height: 1.4;
}

.person__name {
  font-size: 12.5px;
  font-weight: 500;
  color: var(--ink);
}

.person__level {
  font-size: 10px;
  color: var(--faint);
}

.city-cell {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
}

.table-foot {
  padding: 4px 20px 14px;
}

.profile {
  display: flex;
  gap: 13px;
  padding-bottom: 18px;
  border-bottom: 1px solid var(--line);
}

.profile__row {
  display: flex;
  align-items: center;
  gap: 8px;
}

.profile__row h3 {
  font-size: 17px;
  font-weight: 600;
}

.profile__meta {
  font-size: 11.5px;
  color: var(--muted);
  margin-top: 3px;
}

.profile__time {
  font-size: 10.5px;
  color: var(--faint);
  margin-top: 2px;
}

.stats {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  margin-top: 16px;
  border: 1px solid var(--line);
  border-radius: 12px;
  overflow: hidden;
}

.stats > div {
  padding: 12px;
  text-align: center;
  border-right: 1px solid var(--line);
}

.stats > div:last-child {
  border-right: none;
}

.stats__value {
  font-size: 16px;
  font-weight: 600;
}

.stats__label {
  font-size: 10px;
  color: var(--faint);
  margin-top: 2px;
}

.block {
  margin-top: 20px;
}

.block__title {
  font-size: 12px;
  font-weight: 600;
  color: var(--ink-2);
  margin-bottom: 9px;
}

.orders {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.orders__item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 9px;
  border: 1px solid var(--line);
  border-radius: 11px;
}

.orders__item img {
  width: 42px;
  height: 42px;
  border-radius: 9px;
  object-fit: cover;
}

.orders__body {
  flex: 1;
  min-width: 0;
}

.orders__title {
  font-size: 12px;
  color: var(--ink);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.orders__meta {
  font-size: 10px;
  color: var(--faint);
}

.orders__amount {
  font-size: 12px;
  font-weight: 600;
}

.orders__empty {
  text-align: center;
  font-size: 11.5px;
  color: var(--faint);
  padding: 20px;
  border: 1px dashed var(--line);
  border-radius: 11px;
}

.foot-hint {
  margin-right: auto;
  font-size: 10.5px;
  color: var(--faint);
}

@media (max-width: 860px) {
  .stat-grid {
    grid-template-columns: minmax(0, 1fr);
  }

  .toolbar__search {
    width: 100%;
  }

  .stat__hint,
  .foot-hint {
    display: none;
  }
}
</style>
