<template>
  <div class="page-enter">
    <PageHeader eyebrow="Support" title="客服工单" desc="处理用户意见与问题反馈，回复会通过站内信通知用户">
      <UiButton variant="secondary" @click="refreshAll('工单已刷新')">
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
          <input v-model="keyword" class="input" placeholder="搜索用户 / 反馈内容 / 联系方式" />
        </div>
        <span class="toolbar__count">共 <b class="num">{{ filtered.length }}</b> 条工单</span>
      </div>

      <UiTable
        :columns="columns"
        :rows="pageRows"
        empty-icon="message"
        empty-title="暂无用户反馈"
        empty-desc="用户在 APP 提交意见后会出现在这里"
      >
        <template #cell-userName="{ row }">
          <div class="person">
            <UiAvatar :src="row.userAvatar" :name="row.userName" :size="28" />
            <span>{{ row.userName || '用户' }}</span>
          </div>
        </template>
        <template #cell-content="{ row }">
          <span class="content" :title="row.content">{{ row.content }}</span>
        </template>
        <template #cell-contact="{ row }">
          <span class="num muted">{{ row.contact || '—' }}</span>
        </template>
        <template #cell-reply="{ row }">
          <span v-if="row.reply" class="reply" :title="row.reply">{{ row.reply }}</span>
          <span v-else class="muted">未回复</span>
        </template>
        <template #cell-status="{ row }">
          <UiTag :tone="row.status === 'pending' ? 'warning' : 'success'" dot>
            {{ row.status === 'pending' ? '待回复' : '已回复' }}
          </UiTag>
        </template>
        <template #cell-createdAt="{ row }">
          <span class="num muted">{{ row.createdAt }}</span>
        </template>
        <template #cell-actions="{ row }">
          <UiButton :variant="row.status === 'pending' ? 'primary' : 'secondary'" size="sm" @click="openReply(row)">
            {{ row.status === 'pending' ? '回复' : '修改回复' }}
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

    <UiModal
      v-model="replyOpen"
      title="回复用户反馈"
      :subtitle="replyTarget ? `${replyTarget.userName} · ${replyTarget.contact}` : ''"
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
            placeholder="回复后会以站内信通知用户"
          />
        </label>
        <p v-if="replyError" class="form__error">{{ replyError }}</p>
      </div>
      <template #footer>
        <UiButton variant="secondary" @click="replyOpen = false">取消</UiButton>
        <UiButton variant="primary" @click="submitReply">发送回复</UiButton>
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
import { db, replyFeedback, refreshAll } from '@/store/admin'
import { toast } from '@/store/ui'

const columns = [
  { key: 'userName', title: '用户', width: 130 },
  { key: 'content', title: '反馈内容', minWidth: 280 },
  { key: 'contact', title: '联系方式', width: 140 },
  { key: 'reply', title: '客服回复', minWidth: 200 },
  { key: 'createdAt', title: '提交时间', width: 150 },
  { key: 'status', title: '状态', width: 100 },
  { key: 'actions', title: '操作', width: 120 }
]

const tab = ref('all')
const keyword = ref('')
const page = ref(1)
const pageSize = ref(8)

const replyOpen = ref(false)
const replyTarget = ref(null)
const replyText = ref('')
const replyError = ref('')

const tabs = computed(() => [
  { key: 'all', label: '全部', count: db.feedback.length },
  { key: 'pending', label: '待回复', count: db.feedback.filter((item) => item.status === 'pending').length },
  { key: 'replied', label: '已回复', count: db.feedback.filter((item) => item.status === 'replied').length }
])

const filtered = computed(() => {
  const text = keyword.value.trim().toLowerCase()
  return db.feedback.filter((item) => {
    if (tab.value !== 'all' && item.status !== tab.value) return false
    if (!text) return true
    return [item.userName, item.content, item.contact, item.reply]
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
  const list = db.feedback
  return [
    {
      label: '待回复',
      value: list.filter((item) => item.status === 'pending').length,
      hint: '需要尽快处理',
      icon: 'bell',
      color: '#8a6425',
      bg: '#fdf6e9'
    },
    {
      label: '已回复',
      value: list.filter((item) => item.status === 'replied').length,
      hint: '已通知用户',
      icon: 'check-circle',
      color: '#2f9e6b',
      bg: '#eaf6f0'
    },
    {
      label: '工单总数',
      value: list.length,
      hint: '累计用户反馈',
      icon: 'message',
      color: '#2f6f9e',
      bg: '#eaf2f9'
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
  const ok = await replyFeedback(replyTarget.value.id, content)
  if (ok) {
    replyOpen.value = false
    toast('回复已发送')
  }
}
</script>

<style lang="scss" scoped>
.content {
  display: block;
  max-width: 340px;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
  font-size: 13px;
  color: #2f2a24;
}

.reply {
  display: block;
  max-width: 240px;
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
