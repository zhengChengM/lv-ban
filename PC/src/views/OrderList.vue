<template>
  <div class="page-enter">
    <PageHeader eyebrow="Orders" title="订单管理" desc="查看全平台订单流转，处理取消与服务异常">
      <UiButton variant="secondary" @click="refresh">
        <template #icon><UiIcon name="refresh" :size="14" /></template>
        刷新
      </UiButton>
    </PageHeader>

    <section class="card list-card">
      <UiTabs v-model="statusTab" :items="statusTabs" />

      <div class="toolbar">
        <div class="search-input toolbar__search">
          <span class="search-icon"><UiIcon name="search" :size="14" /></span>
          <input v-model="keyword" class="input" placeholder="搜索订单号 / 游客 / 地陪" />
        </div>
        <select v-model="city" class="select toolbar__select">
          <option value="all">全部城市</option>
          <option v-for="item in cityOptions" :key="item.id" :value="item.name">{{ item.name }}</option>
        </select>
        <select v-model="range" class="select toolbar__select">
          <option value="all">全部时间</option>
          <option value="7">近 7 天</option>
          <option value="30">近 30 天</option>
        </select>
        <span class="toolbar__count">共 <b class="num">{{ filtered.length }}</b> 笔订单</span>
      </div>

      <UiTable
        :columns="columns"
        :rows="pageRows"
        :loading="loading"
        clickable
        empty-icon="receipt"
        empty-title="没有匹配的订单"
        @row-click="openDetail"
      >
        <template #cell-id="{ row }">
          <div class="order-id">
            <span class="num">{{ row.id }}</span>
            <span class="order-id__channel">{{ row.channel }}</span>
          </div>
        </template>
        <template #cell-title="{ row }">
          <div class="goods-cell">
            <img :src="row.cover" :alt="row.title" class="goods-cell__cover" />
            <div class="goods-cell__body">
              <span class="goods-cell__title">{{ row.title }}</span>
              <span class="goods-cell__meta">{{ row.type }} · {{ row.city }}</span>
            </div>
          </div>
        </template>
        <template #cell-tourist="{ row }">
          <div class="user-cell">
            <UiAvatar :src="row.tourist.avatar" :name="row.tourist.name" :size="26" />
            <div class="user-cell__body">
              <span>{{ row.tourist.name }}</span>
              <span class="user-cell__phone">{{ maskPhone(row.tourist.phone) }}</span>
            </div>
          </div>
        </template>
        <template #cell-guide="{ row }">
          <div class="user-cell">
            <UiAvatar :src="row.guide.avatar" :name="row.guide.name" :size="26" />
            <span>{{ row.guide.name }}</span>
          </div>
        </template>
        <template #cell-appointDate="{ row }">
          <span class="num">{{ row.appointDate }}</span>
        </template>
        <template #cell-amount="{ row }">
          <span class="amount num">{{ formatMoney(row.amount) }}</span>
        </template>
        <template #cell-status="{ row }">
          <UiTag :tone="statusMeta(row.status).tone" dot>{{ statusMeta(row.status).label }}</UiTag>
        </template>
        <template #cell-actions="{ row }">
          <UiButton variant="ghost" size="sm" @click.stop="openDetail(row)">
            详情<UiIcon name="chevron-right" :size="12" />
          </UiButton>
        </template>
      </UiTable>

      <div class="table-foot">
        <UiPagination
          v-model:page="page"
          v-model:page-size="pageSize"
          :total="filtered.length"
          :page-sizes="[10, 20, 50]"
        />
      </div>
    </section>

    <UiDrawer v-model="drawerOpen" :title="selected?.id || ''" eyebrow="Order Detail" :subtitle="selected?.createdAt">
      <template v-if="selected">
        <div class="detail-status">
          <div>
            <p class="detail-status__label">当前状态</p>
            <UiTag :tone="statusMeta(selected.status).tone" dot>{{ statusMeta(selected.status).label }}</UiTag>
          </div>
          <p class="detail-status__desc">{{ statusMeta(selected.status).desc }}</p>
        </div>

        <div class="detail-goods">
          <img :src="selected.cover" :alt="selected.title" />
          <div class="detail-goods__body">
            <p class="detail-goods__title">{{ selected.title }}</p>
            <p class="detail-goods__meta">{{ selected.type }} · {{ selected.city }} · {{ selected.people }} 人</p>
            <p class="detail-goods__date">预约日期 {{ selected.appointDate }}</p>
          </div>
          <span class="detail-goods__amount num">{{ formatMoney(selected.amount) }}</span>
        </div>

        <div class="detail-section">
          <p class="detail-section__title">参与双方</p>
          <div class="party-grid">
            <div class="party">
              <UiAvatar :src="selected.tourist.avatar" :name="selected.tourist.name" :size="34" />
              <div>
                <p class="party__name">{{ selected.tourist.name }}<UiTag tone="gray" size="sm">游客</UiTag></p>
                <p class="party__meta">{{ maskPhone(selected.tourist.phone) }}</p>
              </div>
            </div>
            <div class="party">
              <UiAvatar :src="selected.guide.avatar" :name="selected.guide.name" :size="34" />
              <div>
                <p class="party__name">{{ selected.guide.name }}<UiTag tone="coral" size="sm">地陪</UiTag></p>
                <p class="party__meta">{{ maskPhone(selected.guide.phone) }}</p>
              </div>
            </div>
          </div>
        </div>

        <div class="detail-section">
          <p class="detail-section__title">订单信息</p>
          <dl class="info-list">
            <div><dt>下单时间</dt><dd class="num">{{ selected.createdAt }}</dd></div>
            <div><dt>支付渠道</dt><dd>{{ selected.channel }}</dd></div>
            <div><dt>服务人数</dt><dd>{{ selected.people }} 人</dd></div>
            <div><dt>计价方式</dt><dd>{{ priceText(selected) }}</dd></div>
            <div class="info-list__wide"><dt>游客备注</dt><dd>{{ selected.note || '无' }}</dd></div>
          </dl>
        </div>

        <div class="detail-section">
          <p class="detail-section__title">金额拆分</p>
          <div class="money-box">
            <div class="money-row"><span>订单总额</span><b class="num">{{ formatMoney(selected.amount) }}</b></div>
            <div class="money-row"><span>平台服务费（15%）</span><span class="num">{{ formatMoney(selected.amount * 0.15) }}</span></div>
            <div class="money-row"><span>地陪应结</span><span class="num">{{ formatMoney(selected.amount * 0.85) }}</span></div>
          </div>
        </div>

        <div class="detail-section">
          <p class="detail-section__title">订单流转</p>
          <ol class="timeline">
            <li v-for="(node, index) in selected.timeline" :key="index" class="timeline__item">
              <span class="timeline__dot" :class="{ 'is-last': index === selected.timeline.length - 1 }" />
              <div class="timeline__body">
                <p class="timeline__label">{{ node.label }}</p>
                <p class="timeline__meta"><span class="num">{{ node.time }}</span> · {{ node.operator }}</p>
              </div>
            </li>
          </ol>
        </div>
      </template>

      <template #footer>
        <UiButton variant="secondary" @click="contactUser">联系游客</UiButton>
        <UiButton
          v-if="selected && selected.status === 2"
          variant="primary"
          @click="finishService"
        >标记服务结束</UiButton>
        <UiButton
          v-if="selected && [0, 1].includes(selected.status)"
          variant="danger"
          @click="cancelOrder"
        >取消订单</UiButton>
      </template>
    </UiDrawer>
  </div>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import PageHeader from '@/components/ui/PageHeader.vue'
import UiButton from '@/components/ui/UiButton.vue'
import UiIcon from '@/components/ui/UiIcon.vue'
import UiTag from '@/components/ui/UiTag.vue'
import UiAvatar from '@/components/ui/UiAvatar.vue'
import UiTable from '@/components/ui/UiTable.vue'
import UiTabs from '@/components/ui/UiTabs.vue'
import UiPagination from '@/components/ui/UiPagination.vue'
import UiDrawer from '@/components/ui/UiDrawer.vue'
import { cancelOrder as cancelOrderAction, db, finishOrder, refreshAll } from '@/store/admin'
import { ORDER_STATUS } from '@/constants/status'
import { formatMoney, maskPhone } from '@/utils/format'
import { confirmAction, toast } from '@/store/ui'

const route = useRoute()

const statusTab = ref('all')
const keyword = ref('')
const city = ref('all')
const range = ref('all')
const page = ref(1)
const pageSize = ref(10)
const loading = ref(true)
const drawerOpen = ref(false)
const selectedId = ref('')

const cityOptions = computed(() => db.cities.filter((item) => item.online))

const statusTabs = computed(() => [
  { key: 'all', label: '全部', count: db.orders.length },
  ...Object.keys(ORDER_STATUS).map((key) => ({
    key: Number(key),
    label: ORDER_STATUS[key].label,
    count: db.orders.filter((order) => order.status === Number(key)).length
  }))
])

const columns = [
  { key: 'id', title: '订单号', width: 180 },
  { key: 'title', title: '服务内容', minWidth: 250 },
  { key: 'tourist', title: '游客', width: 132 },
  { key: 'guide', title: '地陪', width: 112 },
  { key: 'appointDate', title: '预约日期', width: 106 },
  { key: 'amount', title: '金额', width: 102, align: 'right' },
  { key: 'status', title: '状态', width: 96 },
  { key: 'actions', title: '操作', width: 88, align: 'right' }
]

const anchorTime = computed(() => {
  const latest = db.orders.reduce((max, order) => {
    const time = new Date(order.createdAt.replace(/-/g, '/')).getTime()
    return time > max ? time : max
  }, 0)
  return latest
})

const filtered = computed(() => {
  const text = keyword.value.trim().toLowerCase()
  return db.orders
    .filter((order) => {
      if (statusTab.value !== 'all' && order.status !== statusTab.value) return false
      if (city.value !== 'all' && order.city !== city.value) return false
      if (range.value !== 'all') {
        const time = new Date(order.createdAt.replace(/-/g, '/')).getTime()
        if (anchorTime.value - time > Number(range.value) * 24 * 60 * 60 * 1000) return false
      }
      if (!text) return true
      return (
        order.id.toLowerCase().includes(text) ||
        order.tourist.name.toLowerCase().includes(text) ||
        order.guide.name.toLowerCase().includes(text) ||
        order.title.toLowerCase().includes(text)
      )
    })
    .sort((a, b) => (a.createdAt < b.createdAt ? 1 : -1))
})

const pageRows = computed(() => filtered.value.slice((page.value - 1) * pageSize.value, page.value * pageSize.value))

const selected = computed(() => db.orders.find((order) => order.id === selectedId.value) || null)

watch([statusTab, keyword, city, range], () => {
  page.value = 1
})

onMounted(() => {
  setTimeout(() => {
    loading.value = false
  }, 380)
  const id = route.query.id
  if (id) {
    selectedId.value = String(id)
    drawerOpen.value = true
  }
})

function statusMeta(status) {
  return ORDER_STATUS[status] || ORDER_STATUS[5]
}

function priceText(order) {
  if (!order) return '—'
  if (order.unit === '/ 人') {
    return `${formatMoney(order.amount / order.people)} ${order.unit} × ${order.people}`
  }
  return `${formatMoney(order.amount)} ${order.unit}（${order.people} 人）`
}

function openDetail(row) {
  selectedId.value = row.id
  drawerOpen.value = true
}

async function refresh() {
  loading.value = true
  await refreshAll('订单数据已刷新')
  loading.value = false
}

async function cancelOrder() {
  if (!selected.value) return
  const ok = await confirmAction({
    title: '取消订单',
    content: `确认取消订单 ${selected.value.id}？取消后将按规则为游客原路退款，操作会记录在订单流转中。`,
    confirmText: '确认取消',
    tone: 'danger'
  })
  if (!ok || !selected.value) return
  const done = await cancelOrderAction(selected.value.id)
  if (done) toast('订单已取消并触发退款')
}

async function finishService() {
  if (!selected.value) return
  const ok = await confirmAction({
    title: '标记服务结束',
    content: '确认该笔订单的服务已经结束？确认后将进入待评价状态。',
    confirmText: '确认结束'
  })
  if (!ok || !selected.value) return
  const done = await finishOrder(selected.value.id)
  if (done) toast('已标记服务结束')
}

function contactUser() {
  toast('已向游客发送服务提醒短信（演示）', 'info')
}
</script>

<style scoped>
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
  width: 260px;
}

.toolbar__select {
  width: 122px;
  height: 37px;
}

.toolbar__count {
  margin-left: auto;
  font-size: 11.5px;
  color: var(--faint);
}

.toolbar__count b {
  color: var(--ink-2);
  font-weight: 600;
}

.order-id {
  display: flex;
  flex-direction: column;
  gap: 1px;
}

.order-id .num {
  font-size: 12px;
  color: var(--ink);
}

.order-id__channel {
  font-size: 10px;
  color: var(--faint);
}

.goods-cell {
  display: flex;
  align-items: center;
  gap: 10px;
}

.goods-cell__cover {
  width: 40px;
  height: 40px;
  border-radius: 10px;
  object-fit: cover;
  background: var(--surface-alt);
  flex-shrink: 0;
}

.goods-cell__body {
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.goods-cell__title {
  font-size: 12.5px;
  color: var(--ink);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  max-width: 260px;
}

.goods-cell__meta {
  font-size: 10.5px;
  color: var(--faint);
}

.user-cell {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12px;
}

.user-cell__body {
  display: flex;
  flex-direction: column;
  line-height: 1.4;
}

.user-cell__phone {
  font-size: 10px;
  color: var(--faint);
  font-variant-numeric: tabular-nums;
}

.amount {
  font-weight: 600;
  color: var(--ink);
}

.table-foot {
  padding: 4px 20px 14px;
}

/* 抽屉 */
.detail-status {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 14px 16px;
  border-radius: 12px;
  background: var(--surface-alt);
  border: 1px solid var(--line);
}

.detail-status__label {
  font-size: 10.5px;
  color: var(--faint);
  margin-bottom: 5px;
}

.detail-status__desc {
  font-size: 11.5px;
  color: var(--muted);
  text-align: right;
  max-width: 220px;
}

.detail-goods {
  display: flex;
  align-items: center;
  gap: 13px;
  margin-top: 16px;
  padding: 14px;
  border: 1px solid var(--line);
  border-radius: 13px;
}

.detail-goods img {
  width: 64px;
  height: 64px;
  border-radius: 11px;
  object-fit: cover;
}

.detail-goods__body {
  flex: 1;
  min-width: 0;
}

.detail-goods__title {
  font-size: 13.5px;
  font-weight: 500;
}

.detail-goods__meta,
.detail-goods__date {
  font-size: 11px;
  color: var(--muted);
  margin-top: 2px;
}

.detail-goods__amount {
  font-size: 16px;
  font-weight: 600;
  color: var(--brand-deep);
}

.detail-section {
  margin-top: 22px;
}

.detail-section__title {
  font-size: 12px;
  font-weight: 600;
  color: var(--ink-2);
  margin-bottom: 10px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.detail-section__title::before {
  content: '';
  width: 3px;
  height: 12px;
  border-radius: 2px;
  background: var(--brand);
}

.party-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
}

.party {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 11px;
  border-radius: 11px;
  background: var(--surface-alt);
}

.party__name {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12.5px;
  font-weight: 500;
}

.party__meta {
  font-size: 10.5px;
  color: var(--faint);
}

.info-list {
  margin: 0;
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 2px 20px;
}

.info-list > div {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  padding: 8px 0;
  border-bottom: 1px dashed var(--line);
  font-size: 12px;
}

.info-list dt {
  color: var(--muted);
  flex-shrink: 0;
}

.info-list dd {
  margin: 0;
  color: var(--ink-2);
  text-align: right;
}

.info-list__wide {
  grid-column: span 2;
}

.money-box {
  padding: 12px 14px;
  border-radius: 12px;
  background: #fdf7f1;
  border: 1px solid #f5e7d9;
}

.money-row {
  display: flex;
  justify-content: space-between;
  font-size: 12px;
  color: var(--muted);
  padding: 4px 0;
}

.money-row:first-child {
  color: var(--ink-2);
}

.money-row b {
  font-size: 14px;
  color: var(--brand-deep);
}

.timeline {
  padding-left: 6px;
}

.timeline__item {
  position: relative;
  display: flex;
  gap: 12px;
  padding-bottom: 16px;
}

.timeline__item:last-child {
  padding-bottom: 0;
}

.timeline__item::before {
  content: '';
  position: absolute;
  left: 4px;
  top: 12px;
  bottom: 0;
  width: 1px;
  background: var(--line);
}

.timeline__item:last-child::before {
  display: none;
}

.timeline__dot {
  width: 9px;
  height: 9px;
  border-radius: 50%;
  background: #fff;
  border: 2px solid var(--line-strong);
  margin-top: 4px;
  flex-shrink: 0;
  z-index: 1;
}

.timeline__dot.is-last {
  border-color: var(--brand);
  background: var(--brand-soft);
}

.timeline__label {
  font-size: 12.5px;
  color: var(--ink);
  font-weight: 500;
}

.timeline__meta {
  font-size: 10.5px;
  color: var(--faint);
  margin-top: 1px;
}

@media (max-width: 860px) {
  .toolbar__search {
    width: 100%;
  }
}
</style>
