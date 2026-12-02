<template>
  <div class="page-enter">
    <PageHeader eyebrow="Services" title="服务商品" desc="审核与维护平台在售的本地玩法服务">
      <UiButton variant="secondary" @click="refreshAll('商品数据已刷新')">
        <template #icon><UiIcon name="refresh" :size="14" /></template>
        刷新
      </UiButton>
      <UiButton variant="primary" @click="toast('商品发布由地陪在 APP 端完成', 'info')">
        <template #icon><UiIcon name="plus" :size="14" /></template>
        新建服务
      </UiButton>
    </PageHeader>

    <section class="card list-card">
      <UiTabs v-model="tab" :items="tabs" />

      <div class="toolbar">
        <div class="search-input toolbar__search">
          <span class="search-icon"><UiIcon name="search" :size="14" /></span>
          <input v-model="keyword" class="input" placeholder="搜索服务名称 / 地陪" />
        </div>
        <select v-model="city" class="select toolbar__select">
          <option value="all">全部城市</option>
          <option v-for="item in cityOptions" :key="item.id" :value="item.name">{{ item.name }}</option>
        </select>
        <select v-model="type" class="select toolbar__select">
          <option value="all">全部类型</option>
          <option v-for="item in GOODS_TYPES" :key="item" :value="item">{{ item }}</option>
        </select>
        <span class="toolbar__count">共 <b class="num">{{ filtered.length }}</b> 个服务</span>
      </div>

      <UiTable :columns="columns" :rows="pageRows" clickable empty-icon="bag" @row-click="openDetail">
        <template #cell-title="{ row }">
          <div class="goods-cell">
            <img :src="row.cover" :alt="row.title" class="goods-cell__cover" />
            <div class="goods-cell__body">
              <span class="goods-cell__title">{{ row.title }}</span>
              <span class="goods-cell__meta">{{ row.guideName }} · {{ row.duration }}</span>
            </div>
          </div>
        </template>
        <template #cell-type="{ row }">
          <UiTag tone="gray" size="sm">{{ row.type }}</UiTag>
        </template>
        <template #cell-city="{ row }">
          <span class="city-cell"><UiIcon name="pin" :size="13" color="#b7afa4" />{{ row.city }}</span>
        </template>
        <template #cell-price="{ row }">
          <span class="price num">{{ formatMoney(row.price) }}</span>
          <span class="price__unit">{{ row.unit }}</span>
        </template>
        <template #cell-sold="{ row }">
          <span class="num">{{ row.sold }}</span>
        </template>
        <template #cell-rating="{ row }">
          <div class="rating">
            <UiIcon name="star-fill" :size="12" color="#dfa54c" />
            <span class="num">{{ row.rating.toFixed(1) }}</span>
          </div>
        </template>
        <template #cell-recommended="{ row }">
          <UiSwitch :model-value="row.recommended" size="sm" @update:model-value="toggleRecommend(row)" />
        </template>
        <template #cell-status="{ row }">
          <UiTag :tone="GOODS_STATUS[row.status].tone" dot>{{ GOODS_STATUS[row.status].label }}</UiTag>
        </template>
        <template #cell-actions="{ row }">
          <div class="row-actions" @click.stop>
            <UiButton v-if="row.status === 'pending'" variant="soft" size="sm" @click="openDetail(row)">审核</UiButton>
            <UiButton v-else-if="row.status === 'online'" variant="ghost" size="sm" @click="offline(row)">下架</UiButton>
            <UiButton v-else variant="ghost" size="sm" @click="online(row)">上线</UiButton>
          </div>
        </template>
      </UiTable>

      <div class="table-foot">
        <UiPagination v-model:page="page" v-model:page-size="pageSize" :total="filtered.length" :page-sizes="[10, 20, 50]" />
      </div>
    </section>

    <UiDrawer
      v-model="drawerOpen"
      title="服务详情"
      eyebrow="Service Detail"
      :subtitle="selected?.id"
      :width="580"
    >
      <template v-if="selected">
        <div class="cover">
          <img :src="selected.cover" :alt="selected.title" />
          <div class="cover__tag">
            <UiTag :tone="GOODS_STATUS[selected.status].tone" dot>{{ GOODS_STATUS[selected.status].label }}</UiTag>
            <UiTag v-if="selected.recommended" tone="coral" size="sm">首页推荐</UiTag>
          </div>
        </div>

        <h3 class="goods-title">{{ selected.title }}</h3>
        <div class="goods-sub">
          <span>{{ selected.type }} · {{ selected.city }}</span>
          <span class="dot-sep" />
          <span>{{ selected.duration }}</span>
          <span class="dot-sep" />
          <span>已售 {{ selected.sold }}</span>
          <span class="goods-sub__rating"><UiIcon name="star-fill" :size="11" color="#dfa54c" />{{ selected.rating }}</span>
        </div>

        <div class="price-box">
          <div>
            <p class="price-box__label">售价</p>
            <p class="price-box__value num">{{ formatMoney(selected.price) }}<span>{{ selected.unit }}</span></p>
          </div>
          <div class="price-box__guide">
            <UiAvatar :src="guideAvatar" :name="selected.guideName" :size="28" />
            <span>{{ selected.guideName }}</span>
          </div>
        </div>

        <div v-if="selected.status === 'forced'" class="alert">
          <UiIcon name="alert" :size="15" color="#d6453d" />
          <div>
            <p class="alert__title">已被强制下线</p>
            <p class="alert__text">{{ selected.forceReason }}</p>
          </div>
        </div>

        <div class="block">
          <p class="block__title">服务介绍</p>
          <p class="block__text">{{ selected.desc }}</p>
        </div>

        <div class="block">
          <p class="block__title">费用包含</p>
          <ul class="check-list">
            <li v-for="item in selected.includes" :key="item">
              <UiIcon name="check" :size="12" color="#2f9e6b" />{{ item }}
            </li>
          </ul>
        </div>

        <div class="block">
          <p class="block__title">费用不含</p>
          <ul class="check-list is-exclude">
            <li v-for="item in selected.excludes" :key="item">
              <UiIcon name="close" :size="11" color="#b7afa4" />{{ item }}
            </li>
          </ul>
        </div>

        <div class="block">
          <p class="block__title">预订须知</p>
          <ul class="rule-list">
            <li v-for="item in selected.rules" :key="item">{{ item }}</li>
          </ul>
        </div>
      </template>

      <template #footer>
        <UiButton variant="secondary" @click="toggleRecommend(selected)">设为推荐</UiButton>
        <UiButton
          v-if="selected && ['online', 'pending'].includes(selected.status)"
          variant="danger"
          @click="openForce"
        >强制下线</UiButton>
        <UiButton
          v-if="selected && selected.status === 'online'"
          variant="secondary"
          @click="offline(selected)"
        >下架服务</UiButton>
        <UiButton
          v-if="selected && ['offline', 'forced', 'pending'].includes(selected.status)"
          variant="primary"
          @click="online(selected)"
        >{{ selected.status === 'pending' ? '审核通过并上线' : '重新上线' }}</UiButton>
      </template>
    </UiDrawer>

    <UiModal v-model="forceOpen" title="强制下线服务" subtitle="该操作会立即停止售卖，并通知地陪整改" :width="460">
      <div class="force-form">
        <div class="quick-reasons">
          <button v-for="item in forceReasons" :key="item" class="quick-reason" @click="forceReason = item">
            {{ item }}
          </button>
        </div>
        <textarea v-model="forceReason" class="textarea" rows="4" placeholder="请填写下线原因与整改要求..." />
        <p v-if="forceError" class="force-error">{{ forceError }}</p>
      </div>
      <template #footer>
        <UiButton variant="secondary" @click="forceOpen = false">取消</UiButton>
        <UiButton variant="danger-solid" @click="confirmForce">确认下线</UiButton>
      </template>
    </UiModal>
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
import UiModal from '@/components/ui/UiModal.vue'
import UiSwitch from '@/components/ui/UiSwitch.vue'
import { db, refreshAll, setGoodsStatus, toggleGoodsRecommend } from '@/store/admin'
import { GOODS_STATUS, GOODS_TYPES } from '@/constants/status'
import { formatMoney } from '@/utils/format'
import { confirmAction, toast } from '@/store/ui'

const route = useRoute()

const tab = ref('all')
const keyword = ref('')
const city = ref('all')
const type = ref('all')
const page = ref(1)
const pageSize = ref(10)
const drawerOpen = ref(false)
const selectedId = ref('')
const forceOpen = ref(false)
const forceReason = ref('')
const forceError = ref('')

const forceReasons = [
  '服务描述包含未授权的代购信息',
  '疑似存在线下交易引导',
  '服务价格与实际结算不一致',
  '用户投诉较多，需补充说明'
]

const columns = [
  { key: 'title', title: '服务内容', minWidth: 280 },
  { key: 'type', title: '类型', width: 104 },
  { key: 'city', title: '城市', width: 104 },
  { key: 'price', title: '价格', width: 122, align: 'right' },
  { key: 'sold', title: '销量', width: 76, align: 'right' },
  { key: 'rating', title: '评分', width: 82 },
  { key: 'recommended', title: '推荐', width: 72 },
  { key: 'status', title: '状态', width: 100 },
  { key: 'actions', title: '操作', width: 90, align: 'right' }
]

const cityOptions = computed(() => db.cities.filter((item) => item.online))

const tabs = computed(() => [
  { key: 'all', label: '全部', count: db.goods.length },
  { key: 'online', label: '已上线', count: db.goods.filter((item) => item.status === 'online').length },
  { key: 'pending', label: '待审核', count: db.goods.filter((item) => item.status === 'pending').length },
  { key: 'offline', label: '已下架', count: db.goods.filter((item) => item.status === 'offline').length },
  { key: 'forced', label: '强制下线', count: db.goods.filter((item) => item.status === 'forced').length }
])

const filtered = computed(() => {
  const text = keyword.value.trim()
  return db.goods.filter((item) => {
    if (tab.value !== 'all' && item.status !== tab.value) return false
    if (city.value !== 'all' && item.city !== city.value) return false
    if (type.value !== 'all' && item.type !== type.value) return false
    if (!text) return true
    return item.title.includes(text) || item.guideName.includes(text)
  })
})

const pageRows = computed(() => filtered.value.slice((page.value - 1) * pageSize.value, page.value * pageSize.value))
const selected = computed(() => db.goods.find((item) => item.id === selectedId.value) || null)
const guideAvatar = computed(() => {
  const guide = db.guides.find((item) => item.id === selected.value?.guideId)
  return guide?.avatar || ''
})

watch([tab, keyword, city, type], () => {
  page.value = 1
})

onMounted(() => {
  if (route.query.guide) keyword.value = String(route.query.guide)
})

function openDetail(row) {
  selectedId.value = row.id
  drawerOpen.value = true
}

function toggleRecommend(row) {
  if (!row) return
  toggleGoodsRecommend(row.id)
  toast(row.recommended ? '已设为首页推荐' : '已取消推荐')
}

function online(row) {
  if (!row) return
  confirmAction({
    title: row.status === 'pending' ? '审核通过' : '重新上线',
    content: `确认将「${row.title}」上线售卖？上线后游客可立即下单。`,
    confirmText: '确认上线'
  }).then((ok) => {
    if (!ok) return
    setGoodsStatus(row.id, 'online')
    toast('服务已上线')
  })
}

function offline(row) {
  if (!row) return
  confirmAction({
    title: '下架服务',
    content: `确认下架「${row.title}」？下架后该服务将无法被预订。`,
    confirmText: '确认下架',
    tone: 'danger'
  }).then((ok) => {
    if (!ok) return
    setGoodsStatus(row.id, 'offline')
    toast('服务已下架', 'info')
  })
}

function openForce() {
  forceReason.value = ''
  forceError.value = ''
  forceOpen.value = true
}

function confirmForce() {
  if (!selected.value) return
  if (!forceReason.value.trim()) {
    forceError.value = '请填写下线原因'
    return
  }
  setGoodsStatus(selected.value.id, 'forced', forceReason.value.trim())
  forceOpen.value = false
  toast('服务已强制下线并通知地陪', 'info')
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
  width: 248px;
}

.toolbar__select {
  width: 120px;
}

.toolbar__count {
  margin-left: auto;
  font-size: 11.5px;
  color: var(--faint);
}

.toolbar__count b {
  color: var(--ink-2);
}

.goods-cell {
  display: flex;
  align-items: center;
  gap: 10px;
}

.goods-cell__cover {
  width: 44px;
  height: 44px;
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
  max-width: 290px;
}

.goods-cell__meta {
  font-size: 10.5px;
  color: var(--faint);
}

.city-cell {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
}

.price {
  font-weight: 600;
  color: var(--ink);
}

.price__unit {
  font-size: 10px;
  color: var(--faint);
  margin-left: 1px;
}

.rating {
  display: inline-flex;
  align-items: center;
  gap: 3px;
  font-size: 12px;
}

.row-actions {
  display: flex;
  justify-content: flex-end;
}

.table-foot {
  padding: 4px 20px 14px;
}

/* 抽屉 */
.cover {
  position: relative;
  border-radius: 14px;
  overflow: hidden;
  height: 168px;
  background: var(--surface-alt);
}

.cover img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.cover__tag {
  position: absolute;
  left: 12px;
  top: 12px;
  display: flex;
  gap: 6px;
}

.goods-title {
  margin-top: 16px;
  font-size: 18px;
  font-weight: 600;
  line-height: 1.4;
}

.goods-sub {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 5px;
  font-size: 11.5px;
  color: var(--muted);
  flex-wrap: wrap;
}

.dot-sep {
  width: 2px;
  height: 2px;
  border-radius: 50%;
  background: var(--faint);
}

.goods-sub__rating {
  display: inline-flex;
  align-items: center;
  gap: 2px;
  color: #a97a24;
}

.price-box {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: 16px;
  padding: 14px 16px;
  border-radius: 13px;
  background: #fdf7f1;
  border: 1px solid #f5e7d9;
}

.price-box__label {
  font-size: 10.5px;
  color: var(--muted);
}

.price-box__value {
  font-size: 23px;
  font-weight: 600;
  color: var(--brand-deep);
  line-height: 1.2;
}

.price-box__value span {
  font-size: 11px;
  font-weight: 400;
  color: var(--muted);
  margin-left: 3px;
}

.price-box__guide {
  display: flex;
  align-items: center;
  gap: 7px;
  font-size: 12px;
  color: var(--ink-2);
}

.alert {
  display: flex;
  gap: 9px;
  margin-top: 14px;
  padding: 12px 14px;
  border-radius: 11px;
  background: var(--danger-soft);
  border: 1px solid #f3d3d0;
}

.alert__title {
  font-size: 12px;
  font-weight: 600;
  color: #a8342d;
}

.alert__text {
  font-size: 11.5px;
  color: #98534d;
  margin-top: 2px;
  line-height: 1.6;
}

.block {
  margin-top: 20px;
}

.block__title {
  font-size: 12px;
  font-weight: 600;
  color: var(--ink-2);
  margin-bottom: 8px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.block__title::before {
  content: '';
  width: 3px;
  height: 12px;
  border-radius: 2px;
  background: var(--brand);
}

.block__text {
  font-size: 12.5px;
  color: var(--ink-2);
  line-height: 1.8;
  background: var(--surface-alt);
  border-radius: 11px;
  padding: 11px 13px;
}

.check-list {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 7px 12px;
}

.check-list li {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  color: var(--ink-2);
}

.check-list.is-exclude li {
  color: var(--muted);
}

.rule-list {
  padding-left: 4px;
}

.rule-list li {
  position: relative;
  padding-left: 12px;
  font-size: 12px;
  color: var(--ink-2);
  line-height: 1.9;
}

.rule-list li::before {
  content: '';
  position: absolute;
  left: 0;
  top: 10px;
  width: 4px;
  height: 4px;
  border-radius: 50%;
  background: var(--faint);
}

.force-form {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.quick-reasons {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.quick-reason {
  font-size: 11px;
  color: var(--muted);
  padding: 5px 9px;
  border-radius: 7px;
  background: var(--surface-alt);
  border: 1px solid var(--line);
}

.quick-reason:hover {
  color: var(--brand-deep);
  border-color: var(--brand-tint);
  background: var(--brand-soft);
}

.force-error {
  font-size: 11px;
  color: var(--danger);
}

@media (max-width: 860px) {
  .toolbar__search {
    width: 100%;
  }
}
</style>
