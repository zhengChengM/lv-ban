<template>
  <div class="page-enter">
    <PageHeader eyebrow="Cities" title="城市运营" desc="管理开通城市、热门推荐与城市供给规模">
      <UiButton variant="secondary" @click="refreshAll('城市配置已刷新')">
        <template #icon><UiIcon name="refresh" :size="14" /></template>
        刷新
      </UiButton>
      <UiButton variant="primary" @click="openCreate">
        <template #icon><UiIcon name="plus" :size="14" /></template>
        新增城市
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
          <input v-model="keyword" class="input" placeholder="搜索城市名称 / 拼音" />
        </div>
        <select v-model="status" class="select toolbar__select">
          <option value="all">全部状态</option>
          <option value="online">已开通</option>
          <option value="offline">未开通</option>
        </select>
        <label class="hot-filter">
          <input v-model="hotOnly" type="checkbox" />
          <span>只看热门</span>
        </label>
        <span class="toolbar__count">共 <b class="num">{{ filtered.length }}</b> 个城市</span>
      </div>

      <UiTable :columns="columns" :rows="pageRows" empty-icon="globe" empty-title="没有匹配的城市">
        <template #cell-sort="{ row }">
          <div class="sort-cell">
            <span class="sort-cell__no num">{{ row.sort }}</span>
            <button class="sort-btn" :disabled="row.sort === 1" @click="moveCity(row.id, -1)">
              <UiIcon name="chevron-up" :size="12" />
            </button>
            <button class="sort-btn" :disabled="row.sort === db.cities.length" @click="moveCity(row.id, 1)">
              <UiIcon name="chevron-down" :size="12" />
            </button>
          </div>
        </template>
        <template #cell-name="{ row }">
          <div class="city-name">
            <span class="city-name__badge">{{ row.name.slice(0, 1) }}</span>
            <div>
              <span class="city-name__name">{{ row.name }}</span>
              <span class="city-name__pinyin">{{ row.pinyin }}</span>
            </div>
          </div>
        </template>
        <template #cell-hot="{ row }">
          <UiSwitch :model-value="row.hot" size="sm" @update:model-value="toggleCityHot(row.id)" />
        </template>
        <template #cell-online="{ row }">
          <UiSwitch :model-value="row.online" size="sm" @update:model-value="toggleCityOnline(row.id)" />
        </template>
        <template #cell-guideCount="{ row }">
          <span class="num">{{ row.guideCount }}</span>
        </template>
        <template #cell-goodsCount="{ row }">
          <span class="num">{{ row.goodsCount }}</span>
        </template>
        <template #cell-gmv="{ row }">
          <span class="num strong">{{ formatMoney(row.gmv) }}</span>
        </template>
        <template #cell-actions="{ row }">
          <UiButton
            variant="ghost"
            size="sm"
            @click="toggleCityOnline(row.id)"
          >{{ row.online ? '关闭城市' : '开通城市' }}</UiButton>
        </template>
      </UiTable>

      <div class="table-foot">
        <UiPagination v-model:page="page" v-model:page-size="pageSize" :total="filtered.length" :page-sizes="[10, 20, 50]" />
      </div>
    </section>

    <UiModal v-model="createOpen" title="新增开通城市" subtitle="新增后默认上线，可在列表中调整排序" :width="440">
      <div class="create-form">
        <div class="field">
          <span class="label">城市名称</span>
          <input v-model="form.name" class="input" placeholder="例如：泉州" />
        </div>
        <div class="field">
          <span class="label">拼音（用于生成城市标识）</span>
          <input v-model="form.pinyin" class="input" placeholder="例如：quanzhou" />
        </div>
        <label class="create-switch">
          <UiSwitch v-model="form.hot" size="sm" />
          <div>
            <p>设为热门城市</p>
            <span>热门城市会出现在 APP 首页快捷入口</span>
          </div>
        </label>
        <p v-if="createError" class="create-error">{{ createError }}</p>
      </div>
      <template #footer>
        <UiButton variant="secondary" @click="createOpen = false">取消</UiButton>
        <UiButton variant="primary" @click="submitCity">确认新增</UiButton>
      </template>
    </UiModal>
  </div>
</template>

<script setup>
import { computed, reactive, ref, watch } from 'vue'
import PageHeader from '@/components/ui/PageHeader.vue'
import UiButton from '@/components/ui/UiButton.vue'
import UiIcon from '@/components/ui/UiIcon.vue'
import UiTable from '@/components/ui/UiTable.vue'
import UiPagination from '@/components/ui/UiPagination.vue'
import UiSwitch from '@/components/ui/UiSwitch.vue'
import UiModal from '@/components/ui/UiModal.vue'
import { addCity, db, moveCity, refreshAll, toggleCityHot, toggleCityOnline } from '@/store/admin'
import { formatMoney } from '@/utils/format'
import { toast } from '@/store/ui'

const keyword = ref('')
const status = ref('all')
const hotOnly = ref(false)
const page = ref(1)
const pageSize = ref(10)
const createOpen = ref(false)
const createError = ref('')
const form = reactive({ name: '', pinyin: '', hot: false })

const columns = [
  { key: 'sort', title: '排序', width: 106 },
  { key: 'name', title: '城市', width: 180 },
  { key: 'letter', title: '首字母', width: 76 },
  { key: 'hot', title: '热门', width: 72 },
  { key: 'online', title: '开通', width: 72 },
  { key: 'guideCount', title: '地陪数', width: 90, align: 'right' },
  { key: 'goodsCount', title: '商品数', width: 90, align: 'right' },
  { key: 'gmv', title: '累计成交', width: 126, align: 'right' },
  { key: 'actions', title: '操作', width: 100, align: 'right' }
]

const stats = computed(() => {
  const online = db.cities.filter((item) => item.online)
  const hot = db.cities.filter((item) => item.hot)
  const guides = db.guides.length
  return [
    { label: '已开通城市', value: online.length, hint: `共 ${db.cities.length} 个城市`, icon: 'globe', bg: '#fdeee8', color: '#c64a2a' },
    { label: '热门城市', value: hot.length, hint: '首页快捷入口', icon: 'star', bg: '#fcf2df', color: '#9c6d0f' },
    { label: '覆盖地陪', value: guides, hint: '已入驻并通过审核', icon: 'users', bg: '#eaf6f0', color: '#237a52' }
  ]
})

const filtered = computed(() => {
  const text = keyword.value.trim().toLowerCase()
  return db.cities.filter((city) => {
    if (status.value === 'online' && !city.online) return false
    if (status.value === 'offline' && city.online) return false
    if (hotOnly.value && !city.hot) return false
    if (!text) return true
    return city.name.toLowerCase().includes(text) || city.pinyin.toLowerCase().includes(text)
  })
})

const pageRows = computed(() => filtered.value.slice((page.value - 1) * pageSize.value, page.value * pageSize.value))

watch([keyword, status, hotOnly], () => {
  page.value = 1
})

function openCreate() {
  form.name = ''
  form.pinyin = ''
  form.hot = false
  createError.value = ''
  createOpen.value = true
}

function submitCity() {
  const name = form.name.trim()
  if (!name) {
    createError.value = '请输入城市名称'
    return
  }
  if (db.cities.some((item) => item.name === name)) {
    createError.value = '该城市已存在'
    return
  }
  addCity({ name, pinyin: form.pinyin.trim(), hot: form.hot })
  createOpen.value = false
  toast(`已开通 ${name}`)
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
  width: 250px;
}

.toolbar__select {
  width: 122px;
}

.hot-filter {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  color: var(--muted);
  cursor: pointer;
  padding: 6px 10px;
  border-radius: 8px;
  background: var(--surface-alt);
  border: 1px solid var(--line);
}

.hot-filter input {
  accent-color: var(--brand);
}

.toolbar__count {
  margin-left: auto;
  font-size: 11.5px;
  color: var(--faint);
}

.toolbar__count b {
  color: var(--ink-2);
}

.sort-cell {
  display: flex;
  align-items: center;
  gap: 3px;
}

.sort-cell__no {
  width: 20px;
  font-size: 11px;
  color: var(--muted);
}

.sort-btn {
  width: 18px;
  height: 18px;
  border-radius: 5px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  color: var(--muted);
  border: 1px solid var(--line);
  background: #fff;
}

.sort-btn:hover:not(:disabled) {
  color: var(--brand);
  border-color: var(--brand-tint);
  background: var(--brand-soft);
}

.sort-btn:disabled {
  opacity: 0.35;
  cursor: not-allowed;
}

.city-name {
  display: flex;
  align-items: center;
  gap: 9px;
}

.city-name__badge {
  width: 30px;
  height: 30px;
  border-radius: 9px;
  background: var(--surface-alt);
  border: 1px solid var(--line);
  color: var(--ink-2);
  font-size: 13px;
  font-weight: 600;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.city-name__name {
  display: block;
  font-size: 12.5px;
  font-weight: 500;
  color: var(--ink);
}

.city-name__pinyin {
  display: block;
  font-size: 10px;
  color: var(--faint);
  letter-spacing: 0.04em;
}

.table-foot {
  padding: 4px 20px 14px;
}

.create-form {
  display: flex;
  flex-direction: column;
  gap: 13px;
}

.create-switch {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 11px 12px;
  border-radius: 10px;
  background: var(--surface-alt);
  border: 1px solid var(--line);
  cursor: pointer;
}

.create-switch p {
  font-size: 12px;
  color: var(--ink-2);
}

.create-switch span {
  font-size: 10.5px;
  color: var(--faint);
}

.create-error {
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
