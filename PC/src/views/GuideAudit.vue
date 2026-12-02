<template>
  <div class="page-enter">
    <PageHeader eyebrow="Guide Review" title="地陪审核" desc="核验实名与资质材料，把控平台服务供给质量">
      <UiButton variant="secondary" @click="refresh">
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
      <UiTabs v-model="tab" :items="tabs" />

      <div class="toolbar">
        <div class="search-input toolbar__search">
          <span class="search-icon"><UiIcon name="search" :size="14" /></span>
          <input v-model="keyword" class="input" placeholder="搜索姓名 / 手机号" />
        </div>
        <select v-model="city" class="select toolbar__select">
          <option value="all">全部城市</option>
          <option v-for="item in cityOptions" :key="item.id" :value="item.name">{{ item.name }}</option>
        </select>
        <span class="toolbar__count">共 <b class="num">{{ filtered.length }}</b> 份申请</span>
      </div>

      <UiTable
        :columns="columns"
        :rows="pageRows"
        clickable
        empty-icon="shield"
        empty-title="当前没有待处理的申请"
        @row-click="openDetail"
      >
        <template #cell-name="{ row }">
          <div class="person">
            <UiAvatar :src="row.avatar" :name="row.name" :size="34" />
            <div class="person__body">
              <span class="person__name">{{ row.name }}</span>
              <span class="person__phone num">{{ maskPhone(row.phone) }}</span>
            </div>
          </div>
        </template>
        <template #cell-city="{ row }">
          <span class="city-cell"><UiIcon name="pin" :size="13" color="#b7afa4" />{{ row.city }}</span>
        </template>
        <template #cell-years="{ row }">
          <span class="num">{{ row.years }} 年</span>
        </template>
        <template #cell-submittedAt="{ row }">
          <span class="num muted">{{ row.submittedAt }}</span>
        </template>
        <template #cell-docs="{ row }">
          <div class="docs-cell">
            <div class="docs-cell__track">
              <span class="docs-cell__fill" :style="{ width: `${docRate(row)}%` }" />
            </div>
            <span class="docs-cell__text num">{{ verifiedCount(row) }}/{{ row.docs.length }}</span>
          </div>
        </template>
        <template #cell-status="{ row }">
          <UiTag :tone="auditMeta(row.status).tone" dot>{{ auditMeta(row.status).label }}</UiTag>
        </template>
        <template #cell-actions="{ row }">
          <UiButton v-if="row.status === 'pending'" variant="soft" size="sm" @click.stop="openDetail(row)">
            去审核
          </UiButton>
          <UiButton v-else variant="ghost" size="sm" @click.stop="openDetail(row)">查看</UiButton>
        </template>
      </UiTable>

      <div class="table-foot">
        <UiPagination v-model:page="page" v-model:page-size="pageSize" :total="filtered.length" :page-sizes="[8, 16, 30]" />
      </div>
    </section>

    <UiDrawer
      v-model="drawerOpen"
      :title="selected?.name || ''"
      eyebrow="Application"
      :subtitle="selected ? `${selected.id} · ${selected.city} · 提交于 ${selected.submittedAt}` : ''"
      :width="560"
    >
      <template v-if="selected">
        <div class="applicant">
          <UiAvatar :src="selected.avatar" :name="selected.name" :size="54" ring />
          <div class="applicant__body">
            <div class="applicant__row">
              <h3>{{ selected.name }}</h3>
              <UiTag :tone="auditMeta(selected.status).tone" dot>{{ auditMeta(selected.status).label }}</UiTag>
            </div>
            <p class="applicant__meta">
              {{ selected.city }} · {{ selected.years }} 年经验 · {{ maskPhone(selected.phone) }}
            </p>
            <div class="applicant__tags">
              <UiTag v-for="tag in selected.tags" :key="tag" tone="gray" size="sm">{{ tag }}</UiTag>
            </div>
          </div>
        </div>

        <div class="block">
          <p class="block__title">自我介绍</p>
          <p class="block__text">{{ selected.intro }}</p>
        </div>

        <div class="block">
          <p class="block__title">服务经历</p>
          <p class="block__text">{{ selected.experience }}</p>
        </div>

        <div class="block">
          <div class="block__head">
            <p class="block__title">资质材料</p>
            <span class="block__badge num">{{ verifiedCount(selected) }}/{{ selected.docs.length }} 已核验</span>
          </div>
          <ul class="docs">
            <li v-for="doc in selected.docs" :key="doc.label" class="docs__item">
              <span class="docs__icon" :class="{ 'is-ok': doc.verified }">
                <UiIcon :name="doc.verified ? 'check' : 'alert'" :size="12" />
              </span>
              <span class="docs__label">{{ doc.label }}</span>
              <span class="docs__state" :class="{ 'is-ok': doc.verified }">
                {{ doc.verified ? '已核验' : '待核验' }}
              </span>
            </li>
          </ul>
        </div>

        <div v-if="selected.status === 'rejected'" class="block reason-box">
          <p class="block__title">驳回原因</p>
          <p class="block__text">{{ selected.reason }}</p>
        </div>

        <div v-if="selected.status !== 'pending'" class="block meta-box">
          <div class="meta-line"><span>审核人</span><b>{{ selected.reviewer }}</b></div>
          <div class="meta-line"><span>审核时间</span><b class="num">{{ selected.reviewedAt }}</b></div>
        </div>
      </template>

      <template #footer>
        <template v-if="selected && selected.status === 'pending'">
          <span class="foot-hint">审核结果将短信通知申请人</span>
          <UiButton variant="danger" @click="openReject">驳回申请</UiButton>
          <UiButton variant="primary" @click="handleApprove">通过审核</UiButton>
        </template>
        <template v-else>
          <UiButton variant="secondary" @click="drawerOpen = false">关闭</UiButton>
        </template>
      </template>
    </UiDrawer>

    <UiModal v-model="rejectOpen" title="驳回入驻申请" subtitle="请填写具体原因，申请人可在 APP 端查看" :width="460">
      <div class="reject-form">
        <div class="quick-reasons">
          <button v-for="item in quickReasons" :key="item" class="quick-reason" @click="rejectReason = item">
            {{ item }}
          </button>
        </div>
        <textarea v-model="rejectReason" class="textarea" rows="4" placeholder="请填写驳回原因..." />
        <p v-if="rejectError" class="reject-error">{{ rejectError }}</p>
      </div>
      <template #footer>
        <UiButton variant="secondary" @click="rejectOpen = false">取消</UiButton>
        <UiButton variant="danger-solid" @click="handleReject">确认驳回</UiButton>
      </template>
    </UiModal>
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
import UiDrawer from '@/components/ui/UiDrawer.vue'
import UiModal from '@/components/ui/UiModal.vue'
import { approveApplication, db, refreshAll, rejectApplication } from '@/store/admin'
import { AUDIT_STATUS } from '@/constants/status'
import { maskPhone } from '@/utils/format'
import { confirmAction, toast } from '@/store/ui'

const tab = ref('pending')
const keyword = ref('')
const city = ref('all')
const page = ref(1)
const pageSize = ref(8)
const drawerOpen = ref(false)
const selectedId = ref('')
const rejectOpen = ref(false)
const rejectReason = ref('')
const rejectError = ref('')

const quickReasons = [
  '证件照片不清晰，请重新上传',
  '服务案例不足，建议补充完整路线',
  '实名信息与证件不一致',
  '资质证明已过期，请更新'
]

const columns = [
  { key: 'name', title: '申请人', width: 190 },
  { key: 'city', title: '城市', width: 110 },
  { key: 'years', title: '经验', width: 86 },
  { key: 'submittedAt', title: '提交时间', width: 152 },
  { key: 'docs', title: '资料完整度', width: 160 },
  { key: 'status', title: '状态', width: 96 },
  { key: 'actions', title: '操作', width: 96, align: 'right' }
]

const cityOptions = computed(() => db.cities.filter((item) => item.online))

const stats = computed(() => {
  const pending = db.applications.filter((item) => item.status === 'pending').length
  const approved = db.applications.filter((item) => item.status === 'approved').length
  const rejected = db.applications.filter((item) => item.status === 'rejected').length
  const rate = approved + rejected ? Math.round((approved / (approved + rejected)) * 100) : 100
  return [
    { label: '待审核申请', value: pending, hint: '需在 24 小时内处理', icon: 'clock', bg: '#fcf2df', color: '#9c6d0f' },
    { label: '已通过', value: approved, hint: '本月累计', icon: 'check-circle', bg: '#eaf6f0', color: '#237a52' },
    { label: '审核通过率', value: `${rate}%`, hint: '近 30 天', icon: 'shield', bg: '#fdeee8', color: '#c64a2a' }
  ]
})

const tabs = computed(() => [
  { key: 'pending', label: '待审核', count: db.applications.filter((item) => item.status === 'pending').length },
  { key: 'approved', label: '已通过', count: db.applications.filter((item) => item.status === 'approved').length },
  { key: 'rejected', label: '已驳回', count: db.applications.filter((item) => item.status === 'rejected').length },
  { key: 'all', label: '全部', count: db.applications.length }
])

const filtered = computed(() => {
  const text = keyword.value.trim()
  return db.applications
    .filter((item) => {
      if (tab.value !== 'all' && item.status !== tab.value) return false
      if (city.value !== 'all' && item.city !== city.value) return false
      if (!text) return true
      return item.name.includes(text) || item.phone.includes(text)
    })
    .sort((a, b) => (a.submittedAt < b.submittedAt ? 1 : -1))
})

const pageRows = computed(() => filtered.value.slice((page.value - 1) * pageSize.value, page.value * pageSize.value))

const selected = computed(() => db.applications.find((item) => item.id === selectedId.value) || null)

watch([tab, keyword, city], () => {
  page.value = 1
})

function auditMeta(status) {
  return AUDIT_STATUS[status] || AUDIT_STATUS.pending
}

function verifiedCount(row) {
  return row.docs.filter((doc) => doc.verified).length
}

function docRate(row) {
  return Math.round((verifiedCount(row) / row.docs.length) * 100)
}

function openDetail(row) {
  selectedId.value = row.id
  drawerOpen.value = true
}

function handleApprove() {
  if (!selected.value) return
  confirmAction({
    title: '通过入驻申请',
    content: `确认 ${selected.value.name} 的实名与资质材料审核通过？通过后将自动开通地陪账号并发送通知。`,
    confirmText: '通过审核'
  }).then((ok) => {
    if (!ok || !selected.value) return
    const name = selected.value.name
    approveApplication(selected.value.id)
    drawerOpen.value = false
    toast(`${name} 的入驻申请已通过`)
  })
}

function openReject() {
  rejectReason.value = ''
  rejectError.value = ''
  rejectOpen.value = true
}

function handleReject() {
  if (!selected.value) return
  if (!rejectReason.value.trim()) {
    rejectError.value = '请填写驳回原因'
    return
  }
  const name = selected.value.name
  rejectApplication(selected.value.id, rejectReason.value.trim())
  rejectOpen.value = false
  drawerOpen.value = false
  toast(`${name} 的申请已驳回`, 'info')
}

function refresh() {
  refreshAll('审核列表已刷新')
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
  text-align: right;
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

.person__phone {
  font-size: 10.5px;
  color: var(--faint);
}

.city-cell {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
}

.docs-cell {
  display: flex;
  align-items: center;
  gap: 8px;
}

.docs-cell__track {
  width: 78px;
  height: 4px;
  border-radius: 999px;
  background: #f1ebe3;
  overflow: hidden;
}

.docs-cell__fill {
  display: block;
  height: 100%;
  border-radius: 999px;
  background: var(--success);
}

.docs-cell__text {
  font-size: 10.5px;
  color: var(--muted);
}

.table-foot {
  padding: 4px 20px 14px;
}

/* 抽屉 */
.applicant {
  display: flex;
  gap: 14px;
  padding-bottom: 18px;
  border-bottom: 1px solid var(--line);
}

.applicant__body {
  flex: 1;
  min-width: 0;
}

.applicant__row {
  display: flex;
  align-items: center;
  gap: 9px;
}

.applicant__row h3 {
  font-size: 17px;
  font-weight: 600;
}

.applicant__meta {
  font-size: 11.5px;
  color: var(--muted);
  margin-top: 2px;
}

.applicant__tags {
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
  margin-top: 8px;
}

.block {
  margin-top: 20px;
}

.block__head {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.block__title {
  font-size: 12px;
  font-weight: 600;
  color: var(--ink-2);
  margin-bottom: 8px;
}

.block__badge {
  font-size: 10.5px;
  color: var(--success);
  margin-bottom: 8px;
}

.block__text {
  font-size: 12.5px;
  color: var(--ink-2);
  line-height: 1.8;
  background: var(--surface-alt);
  border-radius: 11px;
  padding: 11px 13px;
}

.docs {
  display: flex;
  flex-direction: column;
  gap: 7px;
}

.docs__item {
  display: flex;
  align-items: center;
  gap: 9px;
  padding: 10px 12px;
  border-radius: 10px;
  border: 1px solid var(--line);
  font-size: 12px;
}

.docs__icon {
  width: 20px;
  height: 20px;
  border-radius: 50%;
  background: var(--warning-soft);
  color: #9c6d0f;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.docs__icon.is-ok {
  background: var(--success-soft);
  color: #237a52;
}

.docs__label {
  color: var(--ink-2);
}

.docs__state {
  margin-left: auto;
  font-size: 10.5px;
  color: #9c6d0f;
}

.docs__state.is-ok {
  color: var(--success);
}

.reason-box .block__text {
  background: var(--danger-soft);
  color: #8f3b35;
}

.meta-box {
  padding: 12px 14px;
  background: var(--surface-alt);
  border-radius: 11px;
}

.meta-line {
  display: flex;
  justify-content: space-between;
  font-size: 11.5px;
  color: var(--muted);
  padding: 3px 0;
}

.meta-line b {
  color: var(--ink-2);
  font-weight: 500;
}

.foot-hint {
  margin-right: auto;
  font-size: 10.5px;
  color: var(--faint);
}

.reject-form {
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

.reject-error {
  font-size: 11px;
  color: var(--danger);
}

@media (max-width: 860px) {
  .stat-grid {
    grid-template-columns: minmax(0, 1fr);
  }

  .toolbar__search {
    width: 100%;
  }

  .stat__hint {
    display: none;
  }
}
</style>
