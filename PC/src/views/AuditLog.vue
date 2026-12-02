<template>
  <div class="page-enter">
    <PageHeader eyebrow="Audit" title="审计日志" desc="记录运营人员在审核、财务与配置上的每一次关键操作">
      <UiButton variant="secondary" @click="refreshAll('审计日志已刷新')">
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
      <div class="toolbar">
        <div class="search-input toolbar__search">
          <span class="search-icon"><UiIcon name="search" :size="14" /></span>
          <input v-model="keyword" class="input" placeholder="搜索动作 / 对象 / 详情 / 操作人" />
        </div>
        <select v-model="operator" class="select toolbar__select">
          <option value="all">全部操作人</option>
          <option v-for="name in operators" :key="name" :value="name">{{ name }}</option>
        </select>
        <span class="toolbar__count">共 <b class="num">{{ filtered.length }}</b> 条记录</span>
      </div>

      <UiTable :columns="columns" :rows="pageRows" empty-icon="shield" empty-title="暂无审计记录" empty-desc="运营人员的关键操作会自动记录在这里">
        <template #cell-time="{ row }">
          <span class="num muted">{{ row.time }}</span>
        </template>
        <template #cell-operator="{ row }">
          <span class="operator">
            <span class="operator__dot" />
            {{ row.operator || '-' }}
          </span>
        </template>
        <template #cell-action="{ row }">
          <span class="action-tag">{{ row.action }}</span>
        </template>
        <template #cell-target="{ row }">
          <span class="target">{{ row.target }}</span>
        </template>
        <template #cell-detail="{ row }">
          <span class="detail" :title="row.detail">{{ row.detail || '-' }}</span>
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
import UiPagination from '@/components/ui/UiPagination.vue'
import { db, refreshAll } from '@/store/admin'

const keyword = ref('')
const operator = ref('all')
const page = ref(1)
const pageSize = ref(10)

const columns = [
  { key: 'time', title: '操作时间', width: 160 },
  { key: 'operator', title: '操作人', width: 130 },
  { key: 'action', title: '操作', width: 150 },
  { key: 'target', title: '操作对象', width: 180 },
  { key: 'detail', title: '详情', minWidth: 280 }
]

const logs = computed(() =>
  [...db.auditLogs].sort((a, b) => String(b.time).localeCompare(String(a.time)))
)

const operators = computed(() => [...new Set(logs.value.map((item) => item.operator).filter(Boolean))])

const filtered = computed(() => {
  const text = keyword.value.trim().toLowerCase()
  return logs.value.filter((item) => {
    if (operator.value !== 'all' && item.operator !== operator.value) return false
    if (!text) return true
    return [item.action, item.target, item.detail, item.operator]
      .filter(Boolean)
      .some((field) => String(field).toLowerCase().includes(text))
  })
})

const pageRows = computed(() => filtered.value.slice((page.value - 1) * pageSize.value, page.value * pageSize.value))

watch([keyword, operator], () => {
  page.value = 1
})

const summary = computed(() => {
  const today = new Date()
  const key = `${today.getFullYear()}-${String(today.getMonth() + 1).padStart(2, '0')}-${String(today.getDate()).padStart(2, '0')}`
  const todayCount = logs.value.filter((item) => String(item.time).startsWith(key)).length
  return [
    {
      label: '累计操作',
      value: logs.value.length,
      hint: '最近 100 条留痕',
      icon: 'shield',
      color: '#e8603c',
      bg: '#fdeee8'
    },
    {
      label: '今日操作',
      value: todayCount,
      hint: '按操作时间统计',
      icon: 'chartline',
      color: '#3b7c89',
      bg: '#eaf3f5'
    },
    {
      label: '操作人数',
      value: operators.value.length,
      hint: '参与审核与配置的运营',
      icon: 'users',
      color: '#2f9e6b',
      bg: '#eaf6f0'
    }
  ]
})
</script>

<style lang="scss" scoped>
.operator {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  color: #2f2a24;

  &__dot {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: #e8603c;
  }
}

.action-tag {
  display: inline-block;
  padding: 3px 10px;
  border-radius: 999px;
  background: #f6efe7;
  color: #8a6425;
  font-size: 12px;
  white-space: nowrap;
}

.target {
  font-size: 13px;
  color: #2f2a24;
}

.detail {
  display: block;
  max-width: 420px;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
  font-size: 13px;
  color: #7c746a;
}
</style>
