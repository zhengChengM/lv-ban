<template>
  <div class="page-enter">
    <PageHeader eyebrow="Refund" title="退款管理" desc="查看用户取消已支付订单后产生的退款记录与渠道凭证">
      <UiButton variant="secondary" @click="refreshAll('退款记录已刷新')">
        <template #icon><UiIcon name="refresh" :size="14" /></template>
        刷新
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
        <p class="stat__value num">{{ item.value }}</p>
        <p class="stat__hint">{{ item.hint }}</p>
      </article>
    </section>

    <section class="card list-card">
      <UiTabs v-model="tab" :items="tabs" />

      <div class="toolbar">
        <div class="search-input toolbar__search">
          <span class="search-icon"><UiIcon name="search" :size="14" /></span>
          <input v-model="keyword" class="input" placeholder="搜索退款单号 / 订单号 / 用户 / 原因" />
        </div>
        <span class="toolbar__count">共 <b class="num">{{ filtered.length }}</b> 笔退款</span>
      </div>

      <UiTable
        :columns="columns"
        :rows="pageRows"
        empty-icon="wallet"
        empty-title="暂无退款记录"
        empty-desc="用户取消已支付订单后会自动生成退款单"
      >
        <template #cell-id="{ row }">
          <span class="num">{{ row.id }}</span>
        </template>
        <template #cell-order="{ row }">
          <div class="order-cell">
            <span class="order-cell__title">{{ row.orderTitle || '—' }}</span>
            <span class="order-cell__no num">{{ row.orderId }}</span>
          </div>
        </template>
        <template #cell-userName="{ row }">
          <div class="person">
            <UiAvatar :src="row.userAvatar" :name="row.userName" :size="28" />
            <span>{{ row.userName || '—' }}</span>
          </div>
        </template>
        <template #cell-amount="{ row }">
          <span class="amount num">-{{ formatMoney(row.amount) }}</span>
        </template>
        <template #cell-reason="{ row }">
          <span class="reason" :title="row.reason">{{ row.reason || '—' }}</span>
        </template>
        <template #cell-status="{ row }">
          <UiTag :tone="statusMeta(row.status).tone" dot>{{ statusMeta(row.status).label }}</UiTag>
        </template>
        <template #cell-createdAt="{ row }">
          <span class="num muted">{{ row.createdAt }}</span>
        </template>
        <template #cell-tradeNo="{ row }">
          <span class="num trade-no">{{ row.tradeNo || '—' }}</span>
        </template>
      </UiTable>

      <div class="table-foot">
        <UiPagination
          v-model:page="page"
          v-model:page-size="pageSize"
          :total="filtered.length"
          :page-sizes="[8, 16, 30]"
        />
      </div>
    </section>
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
import UiTabs from '@/components/ui/UiTabs.vue'
import UiPagination from '@/components/ui/UiPagination.vue'
import { db, refreshAll } from '@/store/admin'
import { formatMoney } from '@/utils/format'

const STATUS = {
  success: { label: '已退款', tone: 'success' },
  processing: { label: '处理中', tone: 'warning' },
  failed: { label: '退款失败', tone: 'danger' }
}

const statusMeta = (status) => STATUS[status] || { label: status || '未知', tone: 'default' }

const tabs = [
  { key: 'all', label: '全部' },
  { key: 'success', label: '已退款' },
  { key: 'processing', label: '处理中' },
  { key: 'failed', label: '失败' }
]

const columns = [
  { key: 'id', title: '退款单号', width: 170 },
  { key: 'order', title: '关联订单', minWidth: 220 },
  { key: 'userName', title: '用户', width: 120 },
  { key: 'amount', title: '退款金额', width: 110 },
  { key: 'reason', title: '退款原因', minWidth: 160 },
  { key: 'status', title: '状态', width: 110 },
  { key: 'createdAt', title: '发起时间', width: 150 },
  { key: 'tradeNo', title: '渠道凭证', minWidth: 190 }
]

const tab = ref('all')
const keyword = ref('')
const page = ref(1)
const pageSize = ref(8)

const filtered = computed(() => {
  const text = keyword.value.trim().toLowerCase()
  return db.refunds.filter((item) => {
    if (tab.value !== 'all' && item.status !== tab.value) return false
    if (!text) return true
    return [item.id, item.orderId, item.orderTitle, item.userName, item.reason, item.tradeNo]
      .filter(Boolean)
      .some((field) => String(field).toLowerCase().includes(text))
  })
})

const pageRows = computed(() =>
  filtered.value.slice((page.value - 1) * pageSize.value, page.value * pageSize.value)
)

watch([tab, keyword], () => {
  page.value = 1
})

const summary = computed(() => {
  const done = db.refunds.filter((item) => item.status === 'success')
  const total = done.reduce((sum, item) => sum + Number(item.amount || 0), 0)
  return [
    {
      label: '累计退款',
      value: formatMoney(total),
      hint: '已成功退回用户',
      icon: 'wallet',
      color: '#d9534f',
      bg: '#fdecea'
    },
    {
      label: '已退款笔数',
      value: done.length,
      hint: '含全部支付渠道',
      icon: 'chartline',
      color: '#2f9e6b',
      bg: '#eaf6f0'
    },
    {
      label: '处理中',
      value: db.refunds.filter((item) => item.status === 'processing').length,
      hint: '等待渠道回调',
      icon: 'trending-up',
      color: '#8a6425',
      bg: '#fdf6e9'
    }
  ]
})
</script>

<style lang="scss" scoped>
.order-cell {
  display: flex;
  flex-direction: column;
  gap: 2px;

  &__title {
    font-size: 13px;
    color: #2f2a24;
  }

  &__no {
    font-size: 12px;
    color: #a39a8e;
  }
}

.reason {
  display: block;
  max-width: 220px;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
  font-size: 13px;
  color: #7c746a;
}

.trade-no {
  font-size: 12px;
  color: #a39a8e;
}

.amount {
  color: #d9534f;
}
</style>
