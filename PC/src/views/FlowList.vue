<template>
  <div class="page-enter">
    <PageHeader eyebrow="Transactions" title="资金流水" desc="平台佣金、提现打款与账户余额的完整记录">
      <UiButton variant="secondary" @click="refreshAll('流水已刷新')">
        <template #icon><UiIcon name="refresh" :size="14" /></template>
        刷新
      </UiButton>
      <UiButton variant="primary" @click="exportFlows">
        <template #icon><UiIcon name="download" :size="14" /></template>
        导出流水
      </UiButton>
    </PageHeader>

    <section class="stat-grid">
      <article v-for="item in summary" :key="item.label" class="card stat">
        <div class="stat__top">
          <span class="stat__label">{{ item.label }}</span>
          <span class="stat__icon" :style="{ background: item.bg, color: item.color }">
            <UiIcon :name="item.icon" :size="15" />
          </span>
        </div>
        <p class="stat__value num" :class="item.tone">{{ item.value }}</p>
        <p class="stat__hint">{{ item.hint }}</p>
      </article>
    </section>

    <section class="card list-card">
      <UiTabs v-model="tab" :items="tabs" />

      <div class="toolbar">
        <div class="search-input toolbar__search">
          <span class="search-icon"><UiIcon name="search" :size="14" /></span>
          <input v-model="keyword" class="input" placeholder="搜索流水号 / 摘要 / 关联单号" />
        </div>
        <select v-model="month" class="select toolbar__select">
          <option value="all">全部时间</option>
          <option value="2026-10">2026 年 10 月</option>
          <option value="2026-09">2026 年 9 月</option>
        </select>
        <span class="toolbar__count">共 <b class="num">{{ filtered.length }}</b> 条流水</span>
      </div>

      <UiTable :columns="columns" :rows="pageRows" empty-icon="chart" empty-title="暂无资金流水">
        <template #cell-id="{ row }">
          <span class="num">{{ row.id }}</span>
        </template>
        <template #cell-type="{ row }">
          <span class="type-tag" :class="row.type === 'income' ? 'is-income' : 'is-expense'">
            <UiIcon :name="row.type === 'income' ? 'trending-up' : 'trending-down'" :size="12" />
            {{ row.type === 'income' ? '收入' : '支出' }}
          </span>
        </template>
        <template #cell-title="{ row }">
          <span class="flow-title">{{ row.title }}</span>
        </template>
        <template #cell-orderId="{ row }">
          <span class="num link-id">{{ row.orderId }}</span>
        </template>
        <template #cell-amount="{ row }">
          <span class="amount num" :class="row.type === 'income' ? 'is-up' : 'is-down'">
            {{ row.type === 'income' ? '+' : '-' }}{{ formatMoney(Math.abs(row.amount), false) }}
          </span>
        </template>
        <template #cell-balance="{ row }">
          <span class="num muted">{{ formatMoney(row.balance) }}</span>
        </template>
        <template #cell-time="{ row }">
          <span class="num muted">{{ row.time }}</span>
        </template>
      </UiTable>

      <div class="table-foot">
        <UiPagination v-model:page="page" v-model:page-size="pageSize" :total="filtered.length" :page-sizes="[10, 20, 50]" />
      </div>
    </section>
  </div>
</template>

<script setup>
import { computed, ref, watch } from 'vue'
import PageHeader from '@/components/ui/PageHeader.vue'
import UiButton from '@/components/ui/UiButton.vue'
import UiIcon from '@/components/ui/UiIcon.vue'
import UiTable from '@/components/ui/UiTable.vue'
import UiTabs from '@/components/ui/UiTabs.vue'
import UiPagination from '@/components/ui/UiPagination.vue'
import { db, refreshAll } from '@/store/admin'
import { formatMoney } from '@/utils/format'
import { downloadCsv } from '@/utils/export'
import { toast } from '@/store/ui'

const tab = ref('all')
const keyword = ref('')
const month = ref('all')
const page = ref(1)
const pageSize = ref(10)

const tabs = computed(() => [
  { key: 'all', label: '全部', count: db.transactions.length },
  { key: 'income', label: '收入', count: db.transactions.filter((item) => item.type === 'income').length },
  { key: 'expense', label: '支出', count: db.transactions.filter((item) => item.type === 'expense').length }
])

const columns = [
  { key: 'id', title: '流水号', width: 150 },
  { key: 'type', title: '类型', width: 92 },
  { key: 'title', title: '摘要', minWidth: 260 },
  { key: 'orderId', title: '关联单号', width: 170 },
  { key: 'amount', title: '金额', width: 130, align: 'right' },
  { key: 'balance', title: '账户余额', width: 126, align: 'right' },
  { key: 'time', title: '时间', width: 150 }
]

const income = computed(() =>
  db.transactions.filter((item) => item.type === 'income').reduce((sum, item) => sum + Math.abs(item.amount), 0)
)
const expense = computed(() =>
  db.transactions.filter((item) => item.type === 'expense').reduce((sum, item) => sum + Math.abs(item.amount), 0)
)

const summary = computed(() => [
  {
    label: '周期收入',
    value: formatMoney(income.value),
    hint: '订单分佣与平台服务费',
    icon: 'trending-up',
    bg: '#eaf6f0',
    color: '#237a52',
    tone: 'is-up'
  },
  {
    label: '周期支出',
    value: formatMoney(expense.value),
    hint: '地陪提现打款',
    icon: 'trending-down',
    bg: '#fdeee8',
    color: '#c64a2a',
    tone: 'is-down'
  },
  {
    label: '账户可用余额',
    value: formatMoney(db.transactions[0]?.balance || 0),
    hint: '结算账户 · 实时',
    icon: 'wallet',
    bg: '#eaf3f5',
    color: '#2b6470',
    tone: ''
  }
])

const filtered = computed(() => {
  const text = keyword.value.trim()
  return db.transactions.filter((item) => {
    if (tab.value !== 'all' && item.type !== tab.value) return false
    if (month.value !== 'all' && !item.time.startsWith(month.value)) return false
    if (!text) return true
    return item.id.includes(text) || item.title.includes(text) || item.orderId.includes(text)
  })
})

const pageRows = computed(() => filtered.value.slice((page.value - 1) * pageSize.value, page.value * pageSize.value))

watch([tab, keyword, month], () => {
  page.value = 1
})

async function exportFlows() {
  try {
    await downloadCsv('/admin/export/transactions', 'lvban-transactions.csv')
    toast('资金流水已导出')
  } catch (error) {
    toast(error.message || '导出失败', 'error')
  }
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
  padding: 16px 18px;
}

.stat__top {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.stat__label {
  font-size: 11.5px;
  color: var(--muted);
}

.stat__icon {
  width: 28px;
  height: 28px;
  border-radius: 9px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.stat__value {
  margin-top: 8px;
  font-size: 24px;
  font-weight: 600;
  line-height: 1.2;
}

.stat__value.is-up {
  color: #237a52;
}

.stat__value.is-down {
  color: var(--brand-deep);
}

.stat__hint {
  margin-top: 3px;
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
  padding: 14px 20px;
  flex-wrap: wrap;
}

.toolbar__search {
  width: 280px;
}

.toolbar__select {
  width: 142px;
}

.toolbar__count {
  margin-left: auto;
  font-size: 11.5px;
  color: var(--faint);
}

.toolbar__count b {
  color: var(--ink-2);
}

.type-tag {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  font-size: 11px;
  padding: 3px 8px;
  border-radius: 999px;
}

.type-tag.is-income {
  color: #237a52;
  background: var(--success-soft);
}

.type-tag.is-expense {
  color: #a8342d;
  background: var(--danger-soft);
}

.flow-title {
  font-size: 12.5px;
  color: var(--ink);
}

.link-id {
  font-size: 11.5px;
  color: var(--muted);
}

.amount {
  font-weight: 600;
}

.amount.is-up {
  color: #237a52;
}

.amount.is-down {
  color: var(--ink-2);
}

.table-foot {
  padding: 4px 20px 14px;
}

@media (max-width: 860px) {
  .stat-grid {
    grid-template-columns: minmax(0, 1fr);
  }

  .toolbar__search {
    width: 100%;
  }
}
</style>
