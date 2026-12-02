<template>
  <div class="page-enter">
    <PageHeader eyebrow="Guides" title="地陪管理" desc="管理已入驻地陪的服务状态、口碑与收入表现">
      <UiButton variant="secondary" @click="refreshAll('地陪名册已刷新')">
        <template #icon><UiIcon name="refresh" :size="14" /></template>
        刷新
      </UiButton>
      <UiButton variant="primary" @click="router.push('/guides/audit')">
        <template #icon><UiIcon name="shield" :size="14" /></template>
        入驻审核
      </UiButton>
    </PageHeader>

    <section class="card list-card">
      <div class="toolbar">
        <div class="search-input toolbar__search">
          <span class="search-icon"><UiIcon name="search" :size="14" /></span>
          <input v-model="keyword" class="input" placeholder="搜索地陪姓名 / 手机号" />
        </div>
        <select v-model="city" class="select toolbar__select">
          <option value="all">全部城市</option>
          <option v-for="item in cityOptions" :key="item.id" :value="item.name">{{ item.name }}</option>
        </select>
        <select v-model="status" class="select toolbar__select">
          <option value="all">全部状态</option>
          <option value="active">服务中</option>
          <option value="paused">已暂停</option>
        </select>
        <span class="toolbar__count">共 <b class="num">{{ filtered.length }}</b> 位地陪</span>
      </div>

      <UiTable :columns="columns" :rows="pageRows" clickable empty-icon="users" @row-click="openDetail">
        <template #cell-name="{ row }">
          <div class="person">
            <UiAvatar :src="row.avatar" :name="row.name" :size="36" />
            <div class="person__body">
              <span class="person__name">
                {{ row.name }}
                <UiIcon v-if="row.verified" name="shield" :size="12" color="#e8603c" />
              </span>
              <span class="person__phone num">{{ maskPhone(row.phone) }}</span>
            </div>
          </div>
        </template>
        <template #cell-city="{ row }">
          <span class="city-cell"><UiIcon name="pin" :size="13" color="#b7afa4" />{{ row.city }}</span>
        </template>
        <template #cell-rating="{ row }">
          <div class="rating">
            <UiIcon name="star-fill" :size="12" color="#dfa54c" />
            <span class="num">{{ row.rating.toFixed(1) }}</span>
            <span class="rating__count">({{ row.reviews }})</span>
          </div>
        </template>
        <template #cell-orders="{ row }">
          <span class="num">{{ row.orders }}</span>
        </template>
        <template #cell-income="{ row }">
          <span class="num strong">{{ formatMoney(row.income) }}</span>
        </template>
        <template #cell-serviceCount="{ row }">
          <span class="num">{{ row.serviceCount }} 个</span>
        </template>
        <template #cell-status="{ row }">
          <UiTag :tone="GUIDE_STATUS[row.status].tone" dot>{{ GUIDE_STATUS[row.status].label }}</UiTag>
        </template>
        <template #cell-actions="{ row }">
          <UiButton variant="ghost" size="sm" @click.stop="openDetail(row)">
            详情<UiIcon name="chevron-right" :size="12" />
          </UiButton>
        </template>
      </UiTable>

      <div class="table-foot">
        <UiPagination v-model:page="page" v-model:page-size="pageSize" :total="filtered.length" :page-sizes="[8, 16, 30]" />
      </div>
    </section>

    <UiDrawer
      v-model="drawerOpen"
      title="地陪档案"
      eyebrow="Guide Profile"
      :subtitle="selected ? `入驻于 ${selected.joinedAt} · ${selected.city}` : ''"
      :width="570"
    >
      <template v-if="selected">
        <div class="hero">
          <div class="hero__bg" :style="{ backgroundImage: `url(${heroArt})` }" />
          <div class="hero__body">
            <UiAvatar :src="selected.avatar" :name="selected.name" :size="62" ring />
            <div class="hero__info">
              <div class="hero__row">
                <h3>{{ selected.name }}</h3>
                <UiTag :tone="GUIDE_STATUS[selected.status].tone" dot>{{ GUIDE_STATUS[selected.status].label }}</UiTag>
              </div>
              <p class="hero__meta">
                {{ selected.city }} · {{ selected.years }} 年地陪经验 · 入驻于 {{ selected.joinedAt }}
              </p>
              <div class="hero__tags">
                <UiTag v-for="tag in selected.tags" :key="tag" size="sm" tone="coral">{{ tag }}</UiTag>
              </div>
            </div>
          </div>
        </div>

        <p class="slogan">“{{ selected.slogan }}”</p>

        <div class="stats">
          <div class="stats__item">
            <p class="stats__value num">{{ selected.rating.toFixed(1) }}</p>
            <p class="stats__label">综合评分</p>
          </div>
          <div class="stats__item">
            <p class="stats__value num">{{ selected.orders }}</p>
            <p class="stats__label">服务单量</p>
          </div>
          <div class="stats__item">
            <p class="stats__value num">{{ selected.reviews }}</p>
            <p class="stats__label">累计评价</p>
          </div>
          <div class="stats__item">
            <p class="stats__value num">{{ formatMoney(selected.income) }}</p>
            <p class="stats__label">累计收入</p>
          </div>
        </div>

        <div class="block">
          <div class="block__head">
            <p class="block__title">在售服务</p>
            <button class="link" @click="goGoods">管理商品<UiIcon name="chevron-right" :size="11" /></button>
          </div>
          <ul class="goods">
            <li v-for="item in guideGoods" :key="item.id" class="goods__item">
              <img :src="item.cover" :alt="item.title" />
              <div class="goods__body">
                <p class="goods__title">{{ item.title }}</p>
                <p class="goods__meta">{{ item.type }} · 已售 {{ item.sold }}</p>
              </div>
              <span class="goods__price num">{{ formatMoney(item.price) }}</span>
              <UiTag :tone="GOODS_STATUS[item.status].tone" size="sm">{{ GOODS_STATUS[item.status].label }}</UiTag>
            </li>
            <li v-if="!guideGoods.length" class="goods__empty">该地陪暂未发布服务</li>
          </ul>
        </div>

        <div class="block">
          <p class="block__title">联系方式</p>
          <div class="contact">
            <div class="contact__item"><UiIcon name="phone" :size="14" color="#8c847a" />{{ selected.phone }}</div>
            <div class="contact__item"><UiIcon name="calendar" :size="14" color="#8c847a" />入驻 {{ selected.joinedAt }}</div>
          </div>
        </div>
      </template>

      <template #footer>
        <span class="foot-hint">暂停后该地陪的商品将不可被预订</span>
        <UiButton variant="secondary" @click="goGoods">查看商品</UiButton>
        <UiButton
          :variant="selected?.status === 'active' ? 'danger' : 'primary'"
          @click="toggleStatus"
        >{{ selected?.status === 'active' ? '暂停服务' : '恢复服务' }}</UiButton>
      </template>
    </UiDrawer>
  </div>
</template>

<script setup>
import { computed, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import PageHeader from '@/components/ui/PageHeader.vue'
import UiButton from '@/components/ui/UiButton.vue'
import UiIcon from '@/components/ui/UiIcon.vue'
import UiTag from '@/components/ui/UiTag.vue'
import UiAvatar from '@/components/ui/UiAvatar.vue'
import UiTable from '@/components/ui/UiTable.vue'
import UiPagination from '@/components/ui/UiPagination.vue'
import UiDrawer from '@/components/ui/UiDrawer.vue'
import { db, refreshAll, toggleGuideStatus } from '@/store/admin'
import { GOODS_STATUS, GUIDE_STATUS } from '@/constants/status'
import { formatMoney, maskPhone } from '@/utils/format'
import { confirmAction, toast } from '@/store/ui'

const router = useRouter()

const keyword = ref('')
const city = ref('all')
const status = ref('all')
const page = ref(1)
const pageSize = ref(8)
const drawerOpen = ref(false)
const selectedId = ref('')

const columns = [
  { key: 'name', title: '地陪', width: 196 },
  { key: 'city', title: '城市', width: 108 },
  { key: 'rating', title: '评分', width: 100 },
  { key: 'orders', title: '服务单量', width: 100, align: 'right' },
  { key: 'income', title: '累计收入', width: 122, align: 'right' },
  { key: 'serviceCount', title: '服务商品', width: 104, align: 'right' },
  { key: 'status', title: '状态', width: 96 },
  { key: 'actions', title: '操作', width: 84, align: 'right' }
]

const cityOptions = computed(() => db.cities.filter((item) => item.online))

const filtered = computed(() => {
  const text = keyword.value.trim()
  return db.guides.filter((item) => {
    if (city.value !== 'all' && item.city !== city.value) return false
    if (status.value !== 'all' && item.status !== status.value) return false
    if (!text) return true
    return item.name.includes(text) || item.phone.includes(text)
  })
})

const pageRows = computed(() => filtered.value.slice((page.value - 1) * pageSize.value, page.value * pageSize.value))
const selected = computed(() => db.guides.find((item) => item.id === selectedId.value) || null)
const guideGoods = computed(() => (selected.value ? db.goods.filter((item) => item.guideId === selected.value.id) : []))
const heroArt = computed(() => '/art/old-town-sunset.svg')

watch([keyword, city, status], () => {
  page.value = 1
})

function openDetail(row) {
  selectedId.value = row.id
  drawerOpen.value = true
}

function goGoods() {
  router.push({ path: '/goods', query: { guide: selected.value?.name } })
}

function toggleStatus() {
  if (!selected.value) return
  const isActive = selected.value.status === 'active'
  confirmAction({
    title: isActive ? '暂停地陪服务' : '恢复地陪服务',
    content: isActive
      ? `暂停后 ${selected.value.name} 的线上服务将全部下架，已预约订单不受影响。`
      : `确认恢复 ${selected.value.name} 的地陪服务？`,
    confirmText: isActive ? '暂停服务' : '恢复服务',
    tone: isActive ? 'danger' : 'primary'
  }).then((ok) => {
    if (!ok || !selected.value) return
    toggleGuideStatus(selected.value.id)
    toast(isActive ? '已暂停该地陪服务' : '已恢复该地陪服务')
  })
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
  padding: 16px 20px;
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
  gap: 9px;
}

.person__body {
  display: flex;
  flex-direction: column;
  line-height: 1.4;
}

.person__name {
  display: flex;
  align-items: center;
  gap: 3px;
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

.rating {
  display: inline-flex;
  align-items: center;
  gap: 3px;
  font-size: 12px;
}

.rating__count {
  font-size: 10.5px;
  color: var(--faint);
}

.table-foot {
  padding: 4px 20px 14px;
}

/* 抽屉 */
.hero {
  position: relative;
  border-radius: 14px;
  overflow: hidden;
  background: linear-gradient(140deg, #f9dfcd, #f3c5ad);
  padding: 16px;
}

.hero__bg {
  position: absolute;
  inset: 0;
  background-size: cover;
  background-position: center;
  opacity: 0.26;
  filter: saturate(0.9);
}

.hero__body {
  position: relative;
  display: flex;
  gap: 14px;
  align-items: center;
}

.hero__info {
  flex: 1;
  min-width: 0;
}

.hero__row {
  display: flex;
  align-items: center;
  gap: 8px;
}

.hero__row h3 {
  font-size: 18px;
  font-weight: 600;
}

.hero__meta {
  font-size: 11px;
  color: #7a5a49;
  margin-top: 2px;
}

.hero__tags {
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
  margin-top: 8px;
}

.slogan {
  margin-top: 13px;
  font-size: 12.5px;
  color: var(--muted);
  font-style: italic;
  padding-left: 2px;
}

.stats {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 1px;
  margin-top: 18px;
  background: var(--line);
  border: 1px solid var(--line);
  border-radius: 12px;
  overflow: hidden;
}

.stats__item {
  background: #fff;
  padding: 13px 12px;
  text-align: center;
}

.stats__value {
  font-size: 17px;
  font-weight: 600;
  line-height: 1.2;
}

.stats__label {
  font-size: 10px;
  color: var(--faint);
  margin-top: 3px;
}

.block {
  margin-top: 22px;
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
  margin-bottom: 9px;
}

.link {
  display: inline-flex;
  align-items: center;
  gap: 1px;
  font-size: 11px;
  color: var(--brand);
  margin-bottom: 9px;
}

.goods {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.goods__item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 9px;
  border: 1px solid var(--line);
  border-radius: 11px;
}

.goods__item img {
  width: 42px;
  height: 42px;
  border-radius: 9px;
  object-fit: cover;
}

.goods__body {
  flex: 1;
  min-width: 0;
}

.goods__title {
  font-size: 12px;
  color: var(--ink);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.goods__meta {
  font-size: 10.5px;
  color: var(--faint);
}

.goods__price {
  font-size: 12.5px;
  font-weight: 600;
  color: var(--brand-deep);
}

.goods__empty {
  padding: 20px;
  text-align: center;
  font-size: 11.5px;
  color: var(--faint);
  border: 1px dashed var(--line);
  border-radius: 11px;
}

.contact {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}

.contact__item {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 11.5px;
  color: var(--ink-2);
  background: var(--surface-alt);
  padding: 9px 12px;
  border-radius: 9px;
}

.foot-hint {
  margin-right: auto;
  font-size: 10.5px;
  color: var(--faint);
}

@media (max-width: 860px) {
  .toolbar__search {
    width: 100%;
  }

  .foot-hint {
    display: none;
  }
}
</style>
