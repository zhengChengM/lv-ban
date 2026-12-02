<template>
  <div class="page-enter">
    <PageHeader eyebrow="Reviews" title="评价管理" desc="查看用户对服务的评价，支持平台回复与隐藏违规内容">
      <UiButton variant="secondary" @click="refreshAll('评价数据已刷新')">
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
          <input v-model="keyword" class="input" placeholder="搜索服务 / 用户 / 评价内容" />
        </div>
        <span class="toolbar__count">共 <b class="num">{{ filtered.length }}</b> 条评价</span>
      </div>

      <UiTable
        :columns="columns"
        :rows="pageRows"
        empty-icon="star"
        empty-title="暂无评价"
        empty-desc="用户完成服务并评价后会出现在这里"
      >
        <template #cell-review="{ row }">
          <div class="review-cell">
            <span class="review-cell__goods">{{ row.goodsTitle || '—' }}</span>
            <span class="review-cell__content" :title="row.content">{{ row.content || '—' }}</span>
          </div>
        </template>
        <template #cell-userName="{ row }">
          <div class="person">
            <UiAvatar :src="row.userAvatar" :name="row.userName" :size="28" />
            <span>{{ row.userName || '匿名用户' }}</span>
          </div>
        </template>
        <template #cell-rating="{ row }">
          <span class="stars">
            <UiIcon
              v-for="i in 5"
              :key="i"
              name="star-fill"
              :size="12"
              :color="i <= row.rating ? '#e0a13c' : '#e7dfd4'"
            />
          </span>
        </template>
        <template #cell-reply="{ row }">
          <span v-if="row.reply" class="reply-text" :title="row.reply">{{ row.reply }}</span>
          <span v-else class="muted">未回复</span>
        </template>
        <template #cell-createdAt="{ row }">
          <span class="num muted">{{ row.createdAt }}</span>
        </template>
        <template #cell-status="{ row }">
          <UiTag :tone="row.status === 'visible' ? 'success' : 'default'" dot>
            {{ row.status === 'visible' ? '展示中' : '已隐藏' }}
          </UiTag>
        </template>
        <template #cell-actions="{ row }">
          <div class="row-actions">
            <UiButton variant="secondary" size="sm" @click="openReply(row)">
              {{ row.reply ? '修改回复' : '回复' }}
            </UiButton>
            <UiButton
              :variant="row.status === 'visible' ? 'danger' : 'secondary'"
              size="sm"
              @click="onToggle(row)"
            >
              {{ row.status === 'visible' ? '隐藏' : '恢复' }}
            </UiButton>
          </div>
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

    <UiModal
      v-model="replyOpen"
      title="回复评价"
      :subtitle="replyTarget ? `${replyTarget.userName} · ${replyTarget.goodsTitle}` : ''"
      :width="480"
    >
      <div class="form">
        <p class="form__quote">{{ replyTarget?.content || '—' }}</p>
        <label class="form__item">
          <span class="form__label">回复内容</span>
          <textarea
            v-model="replyText"
            class="textarea"
            rows="4"
            maxlength="500"
            placeholder="回复会展示在评价下方，并通知用户"
          />
        </label>
        <p v-if="replyError" class="form__error">{{ replyError }}</p>
      </div>
      <template #footer>
        <UiButton variant="secondary" @click="replyOpen = false">取消</UiButton>
        <UiButton variant="primary" @click="submitReply">提交回复</UiButton>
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
import UiModal from '@/components/ui/UiModal.vue'
import UiPagination from '@/components/ui/UiPagination.vue'
import { db, replyReview, toggleReview, refreshAll } from '@/store/admin'
import { toast } from '@/store/ui'

const tabs = [
  { key: 'all', label: '全部' },
  { key: 'good', label: '好评' },
  { key: 'bad', label: '差评' },
  { key: 'hidden', label: '已隐藏' }
]

const columns = [
  { key: 'review', title: '服务与评价', minWidth: 280 },
  { key: 'userName', title: '用户', width: 130 },
  { key: 'rating', title: '评分', width: 110 },
  { key: 'reply', title: '平台回复', minWidth: 200 },
  { key: 'createdAt', title: '评价时间', width: 150 },
  { key: 'status', title: '状态', width: 100 },
  { key: 'actions', title: '操作', width: 170 }
]

const tab = ref('all')
const keyword = ref('')
const page = ref(1)
const pageSize = ref(8)

const replyOpen = ref(false)
const replyTarget = ref(null)
const replyText = ref('')
const replyError = ref('')

const filtered = computed(() => {
  const text = keyword.value.trim().toLowerCase()
  return db.reviews.filter((item) => {
    if (tab.value === 'hidden' && item.status !== 'hidden') return false
    if (tab.value !== 'hidden' && item.status === 'hidden') return false
    if (tab.value === 'good' && item.rating < 4) return false
    if (tab.value === 'bad' && item.rating > 2) return false
    if (!text) return true
    return [item.goodsTitle, item.userName, item.content, item.guideName]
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
  const list = db.reviews
  const rated = list.length
  const good = list.filter((item) => item.rating >= 4).length
  return [
    {
      label: '评价总数',
      value: rated,
      hint: '含隐藏评价',
      icon: 'star',
      color: '#c64a2a',
      bg: '#fdeee8'
    },
    {
      label: '好评率',
      value: `${rated ? Math.round((good / rated) * 100) : 0}%`,
      hint: '4 星及以上',
      icon: 'trending-up',
      color: '#2f9e6b',
      bg: '#eaf6f0'
    },
    {
      label: '已回复',
      value: list.filter((item) => item.reply).length,
      hint: '平台或地陪回复',
      icon: 'message',
      color: '#2f6f9e',
      bg: '#eaf2f9'
    },
    {
      label: '已隐藏',
      value: list.filter((item) => item.status === 'hidden').length,
      hint: '不在前台展示',
      icon: 'eye',
      color: '#8a6425',
      bg: '#fdf6e9'
    }
  ]
})

function openReply(row) {
  replyTarget.value = row
  replyText.value = row.reply || ''
  replyError.value = ''
  replyOpen.value = true
}

async function submitReply() {
  const content = replyText.value.trim()
  if (!content) {
    replyError.value = '请填写回复内容'
    return
  }
  if (!replyTarget.value) return
  const ok = await replyReview(replyTarget.value.id, content)
  if (ok) {
    replyOpen.value = false
    toast('回复已发布')
  }
}

async function onToggle(row) {
  const ok = await toggleReview(row.id)
  if (ok) toast(row.status === 'visible' ? '评价已隐藏' : '评价已恢复展示')
}
</script>

<style lang="scss" scoped>
.review-cell {
  display: flex;
  flex-direction: column;
  gap: 3px;
  min-width: 0;

  &__goods {
    font-size: 13px;
    font-weight: 600;
    color: #2f2a24;
  }

  &__content {
    font-size: 12px;
    color: #8c847a;
    overflow: hidden;
    white-space: nowrap;
    text-overflow: ellipsis;
    max-width: 320px;
  }
}

.stars {
  display: inline-flex;
  gap: 2px;
}

.reply-text {
  display: block;
  max-width: 220px;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
  font-size: 12px;
  color: #7c746a;
}

.muted {
  color: #a39a8e;
  font-size: 12px;
}

.row-actions {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
}

.form__quote {
  margin: 0 0 12px;
  padding: 10px 12px;
  border-radius: 8px;
  background: #fbf7f1;
  font-size: 12px;
  line-height: 1.6;
  color: #7c746a;
}

.textarea {
  width: 100%;
  min-height: 96px;
  padding: 10px 12px;
  border-radius: 10px;
  border: 1px solid #e8e0d5;
  background: #fff;
  font-size: 13px;
  line-height: 1.6;
  color: #2f2a24;
  resize: vertical;
  outline: none;

  &:focus {
    border-color: #e8603c;
    box-shadow: 0 0 0 3px rgba(232, 96, 60, 0.12);
  }
}
</style>
