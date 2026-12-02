<template>
  <div class="page-enter">
    <PageHeader eyebrow="Settlement" title="提现审核" desc="审核地陪提现申请，核对收款账户与结算金额">
      <UiButton variant="secondary" @click="refreshAll('提现列表已刷新')">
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
          <input v-model="keyword" class="input" placeholder="搜索申请单号 / 地陪" />
        </div>
        <select v-model="account" class="select toolbar__select">
          <option value="all">全部账户</option>
          <option value="支付宝">支付宝</option>
          <option value="银行卡">银行卡</option>
        </select>
        <span class="toolbar__count">共 <b class="num">{{ filtered.length }}</b> 笔申请</span>
      </div>

      <UiTable :columns="columns" :rows="pageRows" empty-icon="wallet" empty-title="没有待处理的提现">
        <template #cell-id="{ row }">
          <span class="num">{{ row.id }}</span>
        </template>
        <template #cell-guideName="{ row }">
          <div class="person">
            <UiAvatar :src="row.avatar" :name="row.guideName" :size="28" />
            <span>{{ row.guideName }}</span>
          </div>
        </template>
        <template #cell-amount="{ row }">
          <span class="amount num">{{ formatMoney(row.amount) }}</span>
        </template>
        <template #cell-account="{ row }">
          <div class="account-cell">
            <span class="account-cell__type">{{ row.account }}</span>
            <span class="account-cell__no num">{{ row.accountNo }}</span>
          </div>
        </template>
        <template #cell-appliedAt="{ row }">
          <span class="num muted">{{ row.appliedAt }}</span>
        </template>
        <template #cell-status="{ row }">
          <UiTag :tone="WITHDRAW_STATUS[row.status].tone" dot>{{ WITHDRAW_STATUS[row.status].label }}</UiTag>
        </template>
        <template #cell-handledAt="{ row }">
          <span class="num muted">{{ row.handledAt || '—' }}</span>
        </template>
        <template #cell-actions="{ row }">
          <div v-if="row.status === 'pending'" class="row-actions">
            <UiButton variant="danger" size="sm" @click="openReject(row)">驳回</UiButton>
            <UiButton variant="primary" size="sm" @click="approve(row)">打款</UiButton>
          </div>
          <span v-else class="done-text">{{ row.status === 'approved' ? '已打款' : '已驳回' }}</span>
        </template>
      </UiTable>

      <div class="table-foot">
        <UiPagination v-model:page="page" v-model:page-size="pageSize" :total="filtered.length" :page-sizes="[8, 16, 30]" />
      </div>
    </section>

    <UiModal v-model="rejectOpen" title="驳回提现申请" subtitle="请填写驳回原因，地陪可在 APP 端查看" :width="460">
      <div class="reject-form">
        <div class="summary-line">
          <UiAvatar :src="rejectRow?.avatar" :name="rejectRow?.guideName" :size="28" />
          <span>{{ rejectRow?.guideName }}</span>
          <b class="num">{{ rejectRow ? formatMoney(rejectRow.amount) : '' }}</b>
          <span class="summary-line__account">{{ rejectRow?.account }} {{ rejectRow?.accountNo }}</span>
        </div>
        <div class="quick-reasons">
          <button v-for="item in quickReasons" :key="item" class="quick-reason" @click="rejectReason = item">
            {{ item }}
          </button>
        </div>
        <textarea v-model="rejectReason" class="textarea" rows="3" placeholder="请填写驳回原因..." />
        <p v-if="rejectError" class="reject-error">{{ rejectError }}</p>
      </div>
      <template #footer>
        <UiButton variant="secondary" @click="rejectOpen = false">取消</UiButton>
        <UiButton variant="danger-solid" @click="confirmReject">确认驳回</UiButton>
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
import UiModal from '@/components/ui/UiModal.vue'
import { approveWithdrawal, db, refreshAll, rejectWithdrawal } from '@/store/admin'
import { WITHDRAW_STATUS } from '@/constants/status'
import { formatMoney } from '@/utils/format'
import { confirmAction, toast } from '@/store/ui'

const tab = ref('pending')
const keyword = ref('')
const account = ref('all')
const page = ref(1)
const pageSize = ref(8)
const rejectOpen = ref(false)
const rejectRow = ref(null)
const rejectReason = ref('')
const rejectError = ref('')

const quickReasons = [
  '收款账户姓名与实名信息不一致',
  '账户信息有误，请重新填写',
  '存在异常订单，结算金额待核实',
  '未完成税务信息登记'
]

const columns = [
  { key: 'id', title: '申请单号', width: 156 },
  { key: 'guideName', title: '地陪', width: 130 },
  { key: 'amount', title: '提现金额', width: 120, align: 'right' },
  { key: 'account', title: '收款账户', minWidth: 180 },
  { key: 'appliedAt', title: '申请时间', width: 150 },
  { key: 'status', title: '状态', width: 96 },
  { key: 'handledAt', title: '处理时间', width: 150 },
  { key: 'actions', title: '操作', width: 132, align: 'right' }
]

const summary = computed(() => {
  const pending = db.withdrawals.filter((item) => item.status === 'pending')
  const approved = db.withdrawals.filter((item) => item.status === 'approved')
  return [
    {
      label: '待处理金额',
      value: formatMoney(pending.reduce((sum, item) => sum + item.amount, 0)),
      hint: `${pending.length} 笔申请等待审核`,
      icon: 'clock',
      bg: '#fcf2df',
      color: '#9c6d0f'
    },
    {
      label: '已打款金额',
      value: formatMoney(approved.reduce((sum, item) => sum + item.amount, 0)),
      hint: '近 30 天累计',
      icon: 'check-circle',
      bg: '#eaf6f0',
      color: '#237a52'
    },
    {
      label: '平均到账时长',
      value: '6.2 小时',
      hint: '打款时效 T+1',
      icon: 'trending-up',
      bg: '#eaf3f5',
      color: '#2b6470'
    }
  ]
})

const tabs = computed(() => [
  { key: 'pending', label: '待处理', count: db.withdrawals.filter((item) => item.status === 'pending').length },
  { key: 'approved', label: '已打款', count: db.withdrawals.filter((item) => item.status === 'approved').length },
  { key: 'rejected', label: '已驳回', count: db.withdrawals.filter((item) => item.status === 'rejected').length },
  { key: 'all', label: '全部', count: db.withdrawals.length }
])

const filtered = computed(() => {
  const text = keyword.value.trim()
  return db.withdrawals.filter((item) => {
    if (tab.value !== 'all' && item.status !== tab.value) return false
    if (account.value !== 'all' && item.account !== account.value) return false
    if (!text) return true
    return item.id.includes(text) || item.guideName.includes(text)
  })
})

const pageRows = computed(() => filtered.value.slice((page.value - 1) * pageSize.value, page.value * pageSize.value))

watch([tab, keyword, account], () => {
  page.value = 1
})

function approve(row) {
  confirmAction({
    title: '确认打款',
    content: `确认向 ${row.guideName} 打款 ${formatMoney(row.amount)}？打款后不可撤回，将生成一条资金流水。`,
    confirmText: '确认打款'
  }).then((ok) => {
    if (!ok) return
    approveWithdrawal(row.id)
    toast('打款成功，已生成结算流水')
  })
}

function openReject(row) {
  rejectRow.value = row
  rejectReason.value = ''
  rejectError.value = ''
  rejectOpen.value = true
}

function confirmReject() {
  if (!rejectReason.value.trim()) {
    rejectError.value = '请填写驳回原因'
    return
  }
  rejectWithdrawal(rejectRow.value.id, rejectReason.value.trim())
  rejectOpen.value = false
  toast('提现申请已驳回', 'info')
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
  width: 250px;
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
  gap: 8px;
  font-size: 12px;
}

.amount {
  font-weight: 600;
  color: var(--ink);
  font-size: 13px;
}

.account-cell {
  display: flex;
  flex-direction: column;
  line-height: 1.45;
}

.account-cell__type {
  font-size: 12px;
  color: var(--ink-2);
}

.account-cell__no {
  font-size: 10px;
  color: var(--faint);
}

.row-actions {
  display: flex;
  gap: 6px;
  justify-content: flex-end;
}

.done-text {
  font-size: 11px;
  color: var(--faint);
}

.table-foot {
  padding: 4px 20px 14px;
}

.reject-form {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.summary-line {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 12px;
  background: var(--surface-alt);
  border-radius: 10px;
  font-size: 12px;
}

.summary-line b {
  color: var(--brand-deep);
}

.summary-line__account {
  margin-left: auto;
  font-size: 10.5px;
  color: var(--faint);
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
}
</style>
