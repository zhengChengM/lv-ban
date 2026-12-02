<template>
  <div class="dashboard page-enter">
    <PageHeader eyebrow="Overview" title="数据概览" :desc="`${periodLabel} · 平台经营、供给与运营待办一览`">
      <div class="seg">
        <button
          v-for="option in periods"
          :key="option.value"
          class="seg__btn"
          :class="{ 'is-active': period === option.value }"
          @click="period = option.value"
        >
          {{ option.label }}
        </button>
      </div>
      <UiButton variant="secondary" size="md" @click="exportReport">
        <template #icon><UiIcon name="download" :size="14" /></template>
        导出报表
      </UiButton>
    </PageHeader>

    <section class="kpi-grid">
      <article v-for="card in kpiCards" :key="card.key" class="card kpi">
        <div class="kpi__top">
          <span class="kpi__label">{{ card.label }}</span>
          <span class="kpi__icon" :style="{ background: card.iconBg, color: card.color }">
            <UiIcon :name="card.icon" :size="15" />
          </span>
        </div>
        <div class="kpi__value num">
          <span v-if="card.prefix" class="kpi__prefix">{{ card.prefix }}</span>{{ card.value }}
        </div>
        <div class="kpi__bottom">
          <span class="delta" :class="card.delta >= 0 ? 'is-up' : 'is-down'">
            <UiIcon :name="card.delta >= 0 ? 'trending-up' : 'trending-down'" :size="13" />
            {{ Math.abs(card.delta).toFixed(1) }}%
          </span>
          <span class="kpi__hint">{{ card.hint }}</span>
          <Sparkline :values="card.series" :color="card.color" :width="74" :height="26" class="kpi__spark" />
        </div>
      </article>
    </section>

    <section class="main-grid">
      <article class="card trend">
        <div class="card-head">
          <div>
            <h2 class="section-title">交易趋势</h2>
            <p class="section-sub">对比上一周期的同口径数据</p>
          </div>
          <div class="trend__controls">
            <div class="metric-tabs">
              <button
                v-for="item in metrics"
                :key="item.key"
                class="metric-tabs__btn"
                :class="{ 'is-active': metric === item.key }"
                @click="metric = item.key"
              >
                {{ item.label }}
              </button>
            </div>
          </div>
        </div>

        <div class="trend__legend">
          <span class="legend-item"><i class="legend-dot" :style="{ background: activeMetric.color }" />本期</span>
          <span v-if="prevValues.length" class="legend-item">
            <i class="legend-dash" />上期
          </span>
        </div>

        <LineChart
          :labels="chart.labels"
          :values="chart.values"
          :prev="prevValues"
          :color="activeMetric.color"
          :unit="activeMetric.unit"
          :height="268"
          :formatter="formatAxis"
        />

        <div class="trend__foot">
          <div class="trend__stat">
            <span class="trend__stat-label">周期累计</span>
            <span class="trend__stat-value num">{{ activeMetricStats.totalLabel }}</span>
          </div>
          <div class="trend__stat">
            <span class="trend__stat-label">日均</span>
            <span class="trend__stat-value num">{{ activeMetricStats.averageLabel }}</span>
          </div>
          <div class="trend__stat">
            <span class="trend__stat-label">峰值日</span>
            <span class="trend__stat-value num">{{ peak.label }} · {{ peak.labelValue }}</span>
          </div>
        </div>
      </article>

      <article class="card todo">
        <div class="card-head">
          <div>
            <h2 class="section-title">待办事项</h2>
            <p class="section-sub">需要今天处理的运营任务</p>
          </div>
          <span class="todo__total num">{{ todoTotal }}</span>
        </div>
        <div class="todo__list">
          <button v-for="item in todos" :key="item.key" class="todo__item" @click="router.push(item.to)">
            <span class="todo__icon" :class="`is-${item.tone}`">
              <UiIcon :name="todoIcon(item.key)" :size="16" />
            </span>
            <span class="todo__body">
              <span class="todo__label">{{ item.label }}</span>
              <span class="todo__desc">{{ item.desc }}</span>
            </span>
            <span class="todo__count num">{{ item.count }}</span>
            <UiIcon name="chevron-right" :size="13" color="#c9bfb1" />
          </button>
        </div>
        <div class="todo__foot">
          <UiIcon name="sparkle" :size="14" color="#c64a2a" />
          <span>保持 24 小时内响应，可提升地陪入驻转化</span>
        </div>
      </article>
    </section>

    <section class="sub-grid">
      <article class="card status">
        <div class="card-head">
          <div>
            <h2 class="section-title">订单状态分布</h2>
            <p class="section-sub">{{ periodLabel }}创建订单</p>
          </div>
        </div>
        <div class="status__body">
          <DonutChart
            :items="statusItems"
            :size="152"
            :center-value="String(statusTotal)"
            center-label="订单总量"
          />
          <ul class="status__legend">
            <li v-for="item in statusItems" :key="item.label" class="status__legend-item">
              <span class="legend-dot" :style="{ background: item.color }" />
              <span class="status__legend-label">{{ item.label }}</span>
              <span class="status__legend-count num">{{ item.value }}</span>
              <span class="status__legend-percent num">{{ percentOf(item.value) }}%</span>
            </li>
          </ul>
        </div>
      </article>

      <article class="card ranking">
        <div class="card-head">
          <div>
            <h2 class="section-title">城市成交排行</h2>
            <p class="section-sub">按已支付订单金额</p>
          </div>
          <button class="link-more" @click="router.push('/cities')">
            城市运营<UiIcon name="chevron-right" :size="12" />
          </button>
        </div>
        <ul class="bar-list">
          <li v-for="(city, index) in cityRank" :key="city.city" class="bar-item">
            <span class="bar-item__rank" :class="{ 'is-top': index < 3 }">{{ index + 1 }}</span>
            <div class="bar-item__body">
              <div class="bar-item__row">
                <span class="bar-item__name">{{ city.city }}</span>
                <span class="bar-item__amount num">{{ formatMoney(city.amount) }}</span>
              </div>
              <div class="bar-item__track">
                <span class="bar-item__fill" :style="{ width: `${(city.amount / maxCityAmount) * 100}%` }" />
              </div>
            </div>
            <span class="bar-item__count num">{{ city.count }} 单</span>
          </li>
          <li v-if="!cityRank.length" class="empty-line">暂无成交数据</li>
        </ul>
      </article>

      <article class="card ranking">
        <div class="card-head">
          <div>
            <h2 class="section-title">地陪成交排行</h2>
            <p class="section-sub">按服务金额与好评综合</p>
          </div>
          <button class="link-more" @click="router.push('/guides')">
            地陪管理<UiIcon name="chevron-right" :size="12" />
          </button>
        </div>
        <ul class="guide-rank">
          <li v-for="(guide, index) in guideRank" :key="guide.id" class="guide-rank__item">
            <span class="guide-rank__index num" :class="{ 'is-top': index === 0 }">{{ String(index + 1).padStart(2, '0') }}</span>
            <UiAvatar :src="guide.avatar" :name="guide.name" :size="34" />
            <div class="guide-rank__info">
              <span class="guide-rank__name">{{ guide.name }}</span>
              <span class="guide-rank__meta">{{ guide.city }} · {{ guide.count }} 单</span>
            </div>
            <div class="guide-rank__right">
              <span class="guide-rank__amount num">{{ formatMoney(guide.amount) }}</span>
              <span class="guide-rank__rating">
                <UiIcon name="star-fill" :size="10" color="#dfa54c" />{{ guide.rating }}
              </span>
            </div>
          </li>
          <li v-if="!guideRank.length" class="empty-line">暂无成交数据</li>
        </ul>
      </article>
    </section>

    <section class="card recent">
      <div class="card-head">
        <div>
          <h2 class="section-title">最新订单</h2>
          <p class="section-sub">最近创建的 6 笔订单</p>
        </div>
        <button class="link-more" @click="router.push('/orders')">
          查看全部<UiIcon name="chevron-right" :size="12" />
        </button>
      </div>
      <UiTable :columns="orderColumns" :rows="recentOrders" clickable @row-click="openOrder">
        <template #cell-id="{ row }">
          <span class="order-id num">{{ row.id }}</span>
        </template>
        <template #cell-title="{ row }">
          <div class="order-goods">
            <img :src="row.cover" :alt="row.title" class="order-goods__cover" />
            <div class="order-goods__body">
              <span class="order-goods__title">{{ row.title }}</span>
              <span class="order-goods__meta">{{ row.city }} · {{ row.people }} 人</span>
            </div>
          </div>
        </template>
        <template #cell-guide="{ row }">
          <div class="guide-cell">
            <UiAvatar :src="row.guide.avatar" :name="row.guide.name" :size="24" />
            <span>{{ row.guide.name }}</span>
          </div>
        </template>
        <template #cell-createdAt="{ row }">
          <span class="num muted">{{ row.createdAt }}</span>
        </template>
        <template #cell-amount="{ row }">
          <span class="amount num">{{ formatMoney(row.amount) }}</span>
        </template>
        <template #cell-status="{ row }">
          <UiTag :tone="statusMeta(row.status).tone" dot>{{ statusMeta(row.status).label }}</UiTag>
        </template>
      </UiTable>
    </section>
  </div>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import PageHeader from '@/components/ui/PageHeader.vue'
import UiButton from '@/components/ui/UiButton.vue'
import UiIcon from '@/components/ui/UiIcon.vue'
import UiTag from '@/components/ui/UiTag.vue'
import UiAvatar from '@/components/ui/UiAvatar.vue'
import UiTable from '@/components/ui/UiTable.vue'
import Sparkline from '@/components/charts/Sparkline.vue'
import LineChart from '@/components/charts/LineChart.vue'
import DonutChart from '@/components/charts/DonutChart.vue'
import { dashboard, loadDashboard, todoSummary, db } from '@/store/admin'
import { ORDER_STATUS } from '@/constants/status'
import { formatCompact, formatMoney, percent } from '@/utils/format'
import { downloadCsv } from '@/utils/export'
import { toast } from '@/store/ui'

const router = useRouter()

const periods = [
  { label: '近 7 天', value: 7 },
  { label: '近 30 天', value: 30 }
]
const period = ref(30)
const metric = ref('gmv')

const EMPTY_SERIES = { labels: [], gmv: [], orders: [], users: [], prevGmv: [] }
const EMPTY_KPI = {
  gmv: 0,
  gmvDelta: 0,
  orderCount: 0,
  orderDelta: 0,
  avgAmount: 0,
  avgDelta: 0,
  newUsers: 0,
  usersDelta: 0,
  positiveRate: 0,
  positiveDelta: 0
}

const series = computed(() => dashboard.series || EMPTY_SERIES)
const kpi = computed(() => dashboard.kpis || EMPTY_KPI)

const periodLabel = computed(() => (period.value === 7 ? '近 7 天' : '近 30 天'))

const kpiCards = computed(() => [
  {
    key: 'gmv',
    label: '成交总额',
    prefix: '¥',
    value: formatCompact(kpi.value.gmv),
    delta: kpi.value.gmvDelta,
    hint: '较上周期',
    icon: 'wallet',
    color: '#e8603c',
    iconBg: '#fdeee8',
    series: series.value.gmv.slice(-14)
  },
  {
    key: 'orders',
    label: '订单总量',
    prefix: '',
    value: formatCompact(kpi.value.orderCount),
    delta: kpi.value.orderDelta,
    hint: '较上周期',
    icon: 'receipt',
    color: '#3b7c89',
    iconBg: '#eaf3f5',
    series: series.value.orders.slice(-14)
  },
  {
    key: 'avg',
    label: '客单价',
    prefix: '¥',
    value: formatCompact(kpi.value.avgAmount),
    delta: kpi.value.avgDelta || 0,
    hint: '已支付订单',
    icon: 'chartline',
    color: '#dfa54c',
    iconBg: '#f9f0dd',
    series: series.value.gmv.slice(-14).map((value, index) => {
      const orders = series.value.orders.slice(-14)[index] || 1
      return value / Math.max(1, orders)
    })
  },
  {
    key: 'users',
    label: '新增用户',
    prefix: '',
    value: formatCompact(kpi.value.newUsers),
    delta: kpi.value.usersDelta,
    hint: '注册游客',
    icon: 'users',
    color: '#2f9e6b',
    iconBg: '#eaf6f0',
    series: series.value.users.slice(-14)
  }
])

const metrics = [
  { key: 'gmv', label: '成交额', color: '#e8603c', unit: '' },
  { key: 'orders', label: '订单量', color: '#3b7c89', unit: '' },
  { key: 'users', label: '新增用户', color: '#2f9e6b', unit: '' }
]

const activeMetric = computed(() => metrics.find((item) => item.key === metric.value))

const chart = computed(() => ({
  labels: series.value.labels,
  values: series.value[metric.value] || []
}))

const prevValues = computed(() => (metric.value === 'gmv' ? series.value.prevGmv : []))

const formatAxis = (value, axis) => {
  if (axis) return formatCompact(value)
  if (metric.value === 'gmv') return formatMoney(value)
  return `${formatCompact(value)}${metric.value === 'orders' ? ' 单' : ' 人'}`
}

const peak = computed(() => {
  const values = chart.value.values
  if (!values.length) return { label: '-', labelValue: '-' }
  const max = Math.max(...values)
  const index = values.indexOf(max)
  const text = metric.value === 'gmv' ? formatMoney(max) : `${formatCompact(max)}${metric.value === 'orders' ? ' 单' : ' 人'}`
  return { label: chart.value.labels[index], labelValue: text }
})

const activeMetricStats = computed(() => {
  const values = chart.value.values
  const total = values.reduce((sum, value) => sum + value, 0)
  const average = values.length ? total / values.length : 0
  const unit = metric.value === 'gmv' ? '' : metric.value === 'orders' ? ' 单' : ' 人'
  return {
    totalLabel: metric.value === 'gmv' ? formatMoney(total) : `${formatCompact(total)}${unit}`,
    averageLabel: metric.value === 'gmv' ? formatMoney(average) : `${formatCompact(average)}${unit}`
  }
})

const todos = computed(() => (dashboard.todos.length ? dashboard.todos : todoSummary()))
const todoTotal = computed(() => todos.value.reduce((sum, item) => sum + item.count, 0))

const statusItems = computed(() =>
  (dashboard.statusDistribution || []).map((item) => ({
    label: ORDER_STATUS[item.status].label,
    value: item.value,
    color: ORDER_STATUS[item.status].color
  }))
)
const statusTotal = computed(() => statusItems.value.reduce((sum, item) => sum + item.value, 0))

const cityRank = computed(() => dashboard.cityRanking || [])
const maxCityAmount = computed(() => Math.max(1, ...cityRank.value.map((item) => item.amount)))
const guideRank = computed(() => dashboard.guideRanking || [])

const orderColumns = [
  { key: 'id', title: '订单号', width: 168 },
  { key: 'title', title: '服务内容', minWidth: 240 },
  { key: 'guide', title: '地陪', width: 120 },
  { key: 'createdAt', title: '创建时间', width: 150 },
  { key: 'amount', title: '金额', width: 110, align: 'right' },
  { key: 'status', title: '状态', width: 100 }
]

const recentOrders = computed(() =>
  [...db.orders].sort((a, b) => (a.createdAt < b.createdAt ? 1 : -1)).slice(0, 6)
)

function percentOf(value) {
  return percent(value, statusTotal.value)
}

function statusMeta(status) {
  return ORDER_STATUS[status] || ORDER_STATUS[5]
}

function todoIcon(key) {
  return { audit: 'shield', goods: 'bag', posts: 'message', withdraw: 'wallet' }[key] || 'info'
}

function openOrder(row) {
  router.push({ path: '/orders', query: { id: row.id } })
}

async function exportReport() {
  try {
    await downloadCsv(`/admin/export/orders?status=all`, 'lvban-orders.csv')
    toast('订单报表已导出')
  } catch (error) {
    toast(error.message || '导出失败', 'error')
  }
}

function syncDashboard() {
  loadDashboard(period.value).catch((error) => toast(error.message || '看板数据加载失败', 'error'))
}

onMounted(syncDashboard)
watch(period, syncDashboard)
</script>

<style scoped>
.dashboard {
  max-width: 1560px;
  margin: 0 auto;
}

.seg {
  display: inline-flex;
  padding: 3px;
  background: #f1ebe3;
  border-radius: 9px;
  gap: 2px;
}

.seg__btn {
  height: 29px;
  padding: 0 12px;
  border-radius: 7px;
  font-size: 12px;
  color: var(--muted);
  transition: all 0.16s ease;
}

.seg__btn.is-active {
  background: #fff;
  color: var(--ink);
  font-weight: 500;
  box-shadow: 0 1px 3px rgba(72, 52, 34, 0.12);
}

/* KPI */
.kpi-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 16px;
  margin-bottom: 16px;
}

.kpi {
  padding: 16px 18px 14px;
  position: relative;
  overflow: hidden;
  transition: transform 0.18s ease, box-shadow 0.18s ease;
}

.kpi:hover {
  transform: translateY(-2px);
  box-shadow: 0 18px 40px -26px rgba(72, 52, 34, 0.45);
}

.kpi__top {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.kpi__label {
  font-size: 12px;
  color: var(--muted);
  letter-spacing: 0.02em;
}

.kpi__icon {
  width: 28px;
  height: 28px;
  border-radius: 9px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.kpi__value {
  margin-top: 9px;
  font-size: 30px;
  font-weight: 600;
  line-height: 1.15;
  letter-spacing: -0.02em;
}

.kpi__prefix {
  font-size: 17px;
  font-weight: 500;
  color: var(--muted);
  margin-right: 2px;
}

.kpi__bottom {
  display: flex;
  align-items: center;
  gap: 7px;
  margin-top: 7px;
  min-height: 26px;
}

.delta {
  display: inline-flex;
  align-items: center;
  gap: 2px;
  font-size: 11.5px;
  font-weight: 600;
  font-variant-numeric: tabular-nums;
}

.delta.is-up {
  color: var(--success);
}

.delta.is-down {
  color: var(--danger);
}

.kpi__hint {
  font-size: 10.5px;
  color: var(--faint);
}

.kpi__spark {
  margin-left: auto;
  opacity: 0.9;
}

/* 主区 */
.main-grid {
  display: grid;
  grid-template-columns: minmax(0, 2.1fr) minmax(300px, 1fr);
  gap: 16px;
  margin-bottom: 16px;
}

.card-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
  padding: 18px 20px 0;
}

.trend {
  padding-bottom: 6px;
}

.trend__controls {
  display: flex;
  align-items: center;
  gap: 10px;
}

.metric-tabs {
  display: flex;
  gap: 2px;
  background: var(--surface-alt);
  border: 1px solid var(--line);
  border-radius: 9px;
  padding: 2px;
}

.metric-tabs__btn {
  height: 26px;
  padding: 0 10px;
  border-radius: 7px;
  font-size: 11.5px;
  color: var(--muted);
  transition: all 0.16s ease;
}

.metric-tabs__btn.is-active {
  background: #fff;
  color: var(--ink);
  font-weight: 500;
  box-shadow: 0 1px 2px rgba(72, 52, 34, 0.1);
}

.trend__legend {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 14px 20px 2px;
}

.legend-item {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 11px;
  color: var(--muted);
}

.legend-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  display: inline-block;
  flex-shrink: 0;
}

.legend-dash {
  width: 14px;
  height: 0;
  border-top: 1.4px dashed #d8cec1;
  display: inline-block;
}

.trend :deep(.line-chart) {
  padding: 0 14px 0 4px;
}

.trend__foot {
  display: flex;
  gap: 40px;
  padding: 6px 22px 16px;
  border-top: 1px solid var(--line-soft);
  margin-top: 10px;
}

.trend__stat {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.trend__stat-label {
  font-size: 10.5px;
  color: var(--faint);
  letter-spacing: 0.06em;
}

.trend__stat-value {
  font-size: 13.5px;
  font-weight: 600;
  color: var(--ink-2);
}

/* 待办 */
.todo {
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.todo__total {
  font-size: 26px;
  font-weight: 600;
  color: var(--brand);
  line-height: 1;
  margin-top: 2px;
}

.todo__list {
  padding: 12px 10px 4px;
  flex: 1;
}

.todo__item {
  width: 100%;
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px;
  border-radius: 11px;
  text-align: left;
  transition: background-color 0.15s ease;
}

.todo__item:hover {
  background: var(--surface-alt);
}

.todo__icon {
  width: 34px;
  height: 34px;
  border-radius: 10px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.todo__icon.is-coral {
  background: var(--brand-soft);
  color: var(--brand-deep);
}

.todo__icon.is-blue {
  background: var(--info-soft);
  color: #2b6470;
}

.todo__icon.is-amber {
  background: var(--warning-soft);
  color: #9c6d0f;
}

.todo__icon.is-green {
  background: var(--success-soft);
  color: #237a52;
}

.todo__body {
  display: flex;
  flex-direction: column;
  min-width: 0;
  flex: 1;
}

.todo__label {
  font-size: 12.5px;
  font-weight: 500;
  color: var(--ink);
}

.todo__desc {
  font-size: 10.5px;
  color: var(--faint);
}

.todo__count {
  font-size: 16px;
  font-weight: 600;
  color: var(--ink-2);
  margin-right: 2px;
}

.todo__foot {
  display: flex;
  align-items: center;
  gap: 7px;
  padding: 11px 18px;
  background: #fdf7f1;
  border-top: 1px solid #f6e9dd;
  font-size: 10.5px;
  color: #a9856f;
}

/* 三列 */
.sub-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 16px;
  margin-bottom: 16px;
}

.status__body {
  display: flex;
  align-items: center;
  gap: 20px;
  padding: 18px 20px 20px;
}

.status__legend {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 7px;
}

.status__legend-item {
  display: flex;
  align-items: center;
  gap: 7px;
  font-size: 11.5px;
}

.status__legend-label {
  color: var(--muted);
}

.status__legend-count {
  margin-left: auto;
  font-weight: 600;
  color: var(--ink-2);
}

.status__legend-percent {
  width: 38px;
  text-align: right;
  color: var(--faint);
  font-size: 10.5px;
}

.bar-list {
  padding: 14px 20px 18px;
  display: flex;
  flex-direction: column;
  gap: 13px;
}

.bar-item {
  display: flex;
  align-items: center;
  gap: 10px;
}

.bar-item__rank {
  width: 17px;
  font-size: 11px;
  color: var(--faint);
  font-weight: 600;
  font-variant-numeric: tabular-nums;
}

.bar-item__rank.is-top {
  color: var(--brand);
}

.bar-item__body {
  flex: 1;
  min-width: 0;
}

.bar-item__row {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 8px;
}

.bar-item__name {
  font-size: 12.5px;
  color: var(--ink-2);
}

.bar-item__amount {
  font-size: 11.5px;
  font-weight: 600;
  color: var(--ink);
}

.bar-item__track {
  margin-top: 5px;
  height: 4px;
  border-radius: 999px;
  background: #f2ece4;
  overflow: hidden;
}

.bar-item__fill {
  display: block;
  height: 100%;
  border-radius: 999px;
  background: linear-gradient(90deg, #f6b394, #e8603c);
  transition: width 0.5s cubic-bezier(0.22, 1, 0.36, 1);
}

.bar-item__count {
  width: 44px;
  text-align: right;
  font-size: 10.5px;
  color: var(--faint);
}

.guide-rank {
  padding: 10px 20px 16px;
}

.guide-rank__item {
  display: flex;
  align-items: center;
  gap: 9px;
  padding: 7px 0;
}

.guide-rank__index {
  width: 19px;
  font-size: 10.5px;
  font-weight: 600;
  color: var(--faint);
}

.guide-rank__index.is-top {
  color: var(--brand);
}

.guide-rank__info {
  display: flex;
  flex-direction: column;
  min-width: 0;
  flex: 1;
}

.guide-rank__name {
  font-size: 12.5px;
  font-weight: 500;
}

.guide-rank__meta {
  font-size: 10.5px;
  color: var(--faint);
}

.guide-rank__right {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 1px;
}

.guide-rank__amount {
  font-size: 12px;
  font-weight: 600;
}

.guide-rank__rating {
  display: inline-flex;
  align-items: center;
  gap: 2px;
  font-size: 10px;
  color: var(--muted);
}

.empty-line {
  padding: 26px 0;
  text-align: center;
  font-size: 12px;
  color: var(--faint);
}

/* 最新订单 */
.recent {
  padding-bottom: 6px;
}

.recent .card-head {
  padding-bottom: 14px;
}

.link-more {
  display: inline-flex;
  align-items: center;
  gap: 1px;
  font-size: 11.5px;
  color: var(--muted);
  padding: 4px 0;
}

.link-more:hover {
  color: var(--brand);
}

.order-id {
  font-size: 12px;
  color: var(--ink-2);
}

.order-goods {
  display: flex;
  align-items: center;
  gap: 10px;
}

.order-goods__cover {
  width: 38px;
  height: 38px;
  border-radius: 9px;
  object-fit: cover;
  background: var(--surface-alt);
}

.order-goods__body {
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.order-goods__title {
  font-size: 12.5px;
  color: var(--ink);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  max-width: 280px;
}

.order-goods__meta {
  font-size: 10.5px;
  color: var(--faint);
}

.guide-cell {
  display: flex;
  align-items: center;
  gap: 7px;
  font-size: 12px;
}

.amount {
  font-weight: 600;
  color: var(--ink);
}

@media (max-width: 1360px) {
  .kpi-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .sub-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .status {
    grid-column: span 1;
  }
}

@media (max-width: 1100px) {
  .main-grid {
    grid-template-columns: minmax(0, 1fr);
  }

  .trend__foot {
    gap: 24px;
  }
}

@media (max-width: 900px) {
  .sub-grid {
    grid-template-columns: minmax(0, 1fr);
  }
}

@media (max-width: 620px) {
  .kpi-grid {
    grid-template-columns: minmax(0, 1fr);
  }

  .kpi__value {
    font-size: 26px;
  }

  .trend__foot {
    flex-wrap: wrap;
    gap: 14px 24px;
  }

  .status__body {
    flex-direction: column;
    align-items: stretch;
  }

  .status :deep(.donut) {
    align-self: center;
  }
}
</style>
