<template>
  <div class="page-enter">
    <PageHeader eyebrow="Coupon" title="优惠券管理" desc="配置满减与折扣券，用户领取后下单自动抵扣">
      <UiButton variant="secondary" @click="refreshAll('优惠券已刷新')">
        <template #icon><UiIcon name="refresh" :size="14" /></template>
        刷新
      </UiButton>
      <UiButton variant="primary" @click="openCreate">
        <template #icon><UiIcon name="plus" :size="14" /></template>
        新建优惠券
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
          <input v-model="keyword" class="input" placeholder="搜索优惠券名称 / 说明" />
        </div>
        <span class="toolbar__count">共 <b class="num">{{ filtered.length }}</b> 张券</span>
      </div>

      <UiTable
        :columns="columns"
        :rows="pageRows"
        empty-icon="gift"
        empty-title="还没有优惠券"
        empty-desc="点击右上角新建第一张优惠券"
      >
        <template #cell-name="{ row }">
          <div class="coupon-cell">
            <span class="coupon-cell__name">{{ row.name }}</span>
            <span class="coupon-cell__desc">{{ row.description || '—' }}</span>
          </div>
        </template>
        <template #cell-type="{ row }">
          <UiTag :tone="row.type === 'percent' ? 'warning' : 'default'">
            {{ row.type === 'percent' ? '折扣券' : '满减券' }}
          </UiTag>
        </template>
        <template #cell-value="{ row }">
          <span class="value num">{{ valueLabel(row) }}</span>
        </template>
        <template #cell-minAmount="{ row }">
          <span class="num muted">满 {{ formatMoney(row.minAmount) }}</span>
        </template>
        <template #cell-stock="{ row }">
          <span class="num">{{ row.claimed }} / {{ row.total || '不限' }}</span>
        </template>
        <template #cell-used="{ row }">
          <span class="num">{{ row.used }}</span>
        </template>
        <template #cell-period="{ row }">
          <div class="period num">
            <span>{{ row.startAt || '即日起' }}</span>
            <span class="period__end">至 {{ row.endAt || '长期' }}</span>
          </div>
        </template>
        <template #cell-status="{ row }">
          <UiTag :tone="row.status === 'active' ? 'success' : 'default'" dot>
            {{ row.status === 'active' ? '启用中' : '已停用' }}
          </UiTag>
        </template>
        <template #cell-actions="{ row }">
          <UiButton
            :variant="row.status === 'active' ? 'danger' : 'secondary'"
            size="sm"
            @click="onToggle(row)"
          >
            {{ row.status === 'active' ? '停用' : '启用' }}
          </UiButton>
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

    <UiModal v-model="createOpen" title="新建优惠券" subtitle="保存后立即在 APP 领券中心展示" :width="520">
      <div class="form">
        <label class="form__item">
          <span class="form__label">券名称</span>
          <input v-model="form.name" class="input" placeholder="如：新人立减 20 元" />
        </label>
        <div class="form__row">
          <label class="form__item">
            <span class="form__label">券类型</span>
            <select v-model="form.type" class="select">
              <option value="fixed">满减券</option>
              <option value="percent">折扣券</option>
            </select>
          </label>
          <label class="form__item">
            <span class="form__label">{{ form.type === 'percent' ? '折扣（85 = 8.5 折）' : '优惠金额（元）' }}</span>
            <input v-model.number="form.value" class="input" type="number" min="1" />
          </label>
        </div>
        <div class="form__row">
          <label class="form__item">
            <span class="form__label">使用门槛（元）</span>
            <input v-model.number="form.minAmount" class="input" type="number" min="0" />
          </label>
          <label class="form__item">
            <span class="form__label">发放总量（0 = 不限）</span>
            <input v-model.number="form.total" class="input" type="number" min="0" />
          </label>
        </div>
        <div class="form__row">
          <label class="form__item">
            <span class="form__label">每人限领</span>
            <input v-model.number="form.perUserLimit" class="input" type="number" min="1" />
          </label>
          <label class="form__item">
            <span class="form__label">开始日期</span>
            <input v-model="form.startAt" class="input" type="date" />
          </label>
          <label class="form__item">
            <span class="form__label">结束日期</span>
            <input v-model="form.endAt" class="input" type="date" />
          </label>
        </div>
        <label class="form__item">
          <span class="form__label">使用说明</span>
          <input v-model="form.description" class="input" placeholder="如：全场城市漫步类商品可用" />
        </label>
        <p v-if="formError" class="form__error">{{ formError }}</p>
      </div>
      <template #footer>
        <UiButton variant="secondary" @click="createOpen = false">取消</UiButton>
        <UiButton variant="primary" @click="submitCreate">创建优惠券</UiButton>
      </template>
    </UiModal>
  </div>
</template>

<script setup>
import { computed, reactive, ref, watch } from 'vue'
import PageHeader from '@/components/ui/PageHeader.vue'
import UiButton from '@/components/ui/UiButton.vue'
import UiIcon from '@/components/ui/UiIcon.vue'
import UiTag from '@/components/ui/UiTag.vue'
import UiTable from '@/components/ui/UiTable.vue'
import UiTabs from '@/components/ui/UiTabs.vue'
import UiModal from '@/components/ui/UiModal.vue'
import UiPagination from '@/components/ui/UiPagination.vue'
import { db, createCoupon, toggleCoupon, refreshAll } from '@/store/admin'
import { toast } from '@/store/ui'
import { formatMoney } from '@/utils/format'

const tabs = [
  { key: 'all', label: '全部' },
  { key: 'active', label: '启用中' },
  { key: 'inactive', label: '已停用' }
]

const columns = [
  { key: 'name', title: '优惠券', minWidth: 220 },
  { key: 'type', title: '类型', width: 96 },
  { key: 'value', title: '优惠', width: 100 },
  { key: 'minAmount', title: '门槛', width: 100 },
  { key: 'stock', title: '已领 / 总量', width: 120 },
  { key: 'used', title: '已使用', width: 88 },
  { key: 'period', title: '有效期', minWidth: 170 },
  { key: 'status', title: '状态', width: 100 },
  { key: 'actions', title: '操作', width: 96 }
]

const tab = ref('all')
const keyword = ref('')
const page = ref(1)
const pageSize = ref(8)

const createOpen = ref(false)
const formError = ref('')
const form = reactive({
  name: '',
  type: 'fixed',
  value: 20,
  minAmount: 99,
  total: 100,
  perUserLimit: 1,
  startAt: '',
  endAt: '',
  description: ''
})

const filtered = computed(() => {
  const text = keyword.value.trim().toLowerCase()
  return db.coupons.filter((item) => {
    if (tab.value !== 'all' && item.status !== tab.value) return false
    if (!text) return true
    return [item.name, item.description]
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
  const list = db.coupons
  return [
    {
      label: '券模板',
      value: list.length,
      hint: `启用中 ${list.filter((item) => item.status === 'active').length} 张`,
      icon: 'gift',
      color: '#c64a2a',
      bg: '#fdeee8'
    },
    {
      label: '累计领取',
      value: list.reduce((sum, item) => sum + Number(item.claimed || 0), 0),
      hint: '用户已领取张数',
      icon: 'user',
      color: '#2f6f9e',
      bg: '#eaf2f9'
    },
    {
      label: '累计核销',
      value: list.reduce((sum, item) => sum + Number(item.used || 0), 0),
      hint: '支付成功即核销',
      icon: 'check-circle',
      color: '#2f9e6b',
      bg: '#eaf6f0'
    },
    {
      label: '剩余库存',
      value: list.reduce((sum, item) => sum + (item.total ? Number(item.remaining || 0) : 0), 0),
      hint: '不含不限量券',
      icon: 'bag',
      color: '#8a6425',
      bg: '#fdf6e9'
    }
  ]
})

function valueLabel(row) {
  if (row.type === 'percent') return `${Number(row.value) / 10} 折`
  return `¥${formatMoney(row.value)}`
}

function openCreate() {
  formError.value = ''
  Object.assign(form, {
    name: '',
    type: 'fixed',
    value: 20,
    minAmount: 99,
    total: 100,
    perUserLimit: 1,
    startAt: '',
    endAt: '',
    description: ''
  })
  createOpen.value = true
}

async function submitCreate() {
  formError.value = ''
  if (!form.name.trim()) {
    formError.value = '请填写优惠券名称'
    return
  }
  if (!form.value || Number(form.value) <= 0) {
    formError.value = '请填写有效的优惠数值'
    return
  }
  const ok = await createCoupon({
    name: form.name.trim(),
    type: form.type,
    value: Number(form.value),
    minAmount: Number(form.minAmount) || 0,
    total: Number(form.total) || 0,
    perUserLimit: Number(form.perUserLimit) || 1,
    startAt: form.startAt,
    endAt: form.endAt,
    description: form.description
  })
  if (ok) {
    createOpen.value = false
    toast('优惠券已创建')
  }
}

async function onToggle(row) {
  const ok = await toggleCoupon(row.id)
  if (ok) toast(row.status === 'active' ? '优惠券已停用' : '优惠券已启用')
}
</script>

<style lang="scss" scoped>
.coupon-cell {
  display: flex;
  flex-direction: column;
  gap: 2px;

  &__name {
    font-size: 13px;
    font-weight: 600;
    color: #2f2a24;
  }

  &__desc {
    font-size: 12px;
    color: #a39a8e;
    overflow: hidden;
    white-space: nowrap;
    text-overflow: ellipsis;
    max-width: 240px;
  }
}

.value {
  color: #c64a2a;
  font-weight: 600;
}

.period {
  display: flex;
  flex-direction: column;
  gap: 2px;
  font-size: 12px;
  color: #7c746a;

  &__end {
    color: #a39a8e;
  }
}

.form__row {
  display: flex;
  gap: 12px;
}
</style>
