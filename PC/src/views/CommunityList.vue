<template>
  <div class="page-enter">
    <PageHeader eyebrow="Community" title="社区内容" desc="审核旅行动态，维护真实、友善的内容氛围">
      <UiButton variant="secondary" @click="refreshAll('社区内容已刷新')">
        <template #icon><UiIcon name="refresh" :size="14" /></template>
        刷新
      </UiButton>
    </PageHeader>

    <section class="card list-card">
      <UiTabs v-model="tab" :items="tabs" />

      <div class="toolbar">
        <div class="search-input toolbar__search">
          <span class="search-icon"><UiIcon name="search" :size="14" /></span>
          <input v-model="keyword" class="input" placeholder="搜索内容 / 作者" />
        </div>
        <select v-model="city" class="select toolbar__select">
          <option value="all">全部城市</option>
          <option v-for="item in cityOptions" :key="item.id" :value="item.name">{{ item.name }}</option>
        </select>
        <div class="toolbar__spacer" />
        <span class="toolbar__count">共 <b class="num">{{ filtered.length }}</b> 条动态</span>
      </div>

      <div class="post-grid">
        <article v-for="post in filtered" :key="post.id" class="post">
          <div class="post__media" :class="`is-${Math.min(post.images.length, 3)}`">
            <img v-for="(image, index) in post.images.slice(0, 3)" :key="index" :src="image" :alt="post.content" />
            <span v-if="post.images.length > 3" class="post__more">+{{ post.images.length - 3 }}</span>
            <span v-if="post.reports" class="post__report">
              <UiIcon name="alert" :size="11" color="#ffffff" />被举报 {{ post.reports }}
            </span>
          </div>

          <div class="post__body">
            <div class="post__author">
              <UiAvatar :src="post.author.avatar" :name="post.author.name" :size="28" />
              <div class="post__author-body">
                <span class="post__author-name">
                  {{ post.author.name }}
                  <UiIcon v-if="post.author.verified" name="shield" :size="11" color="#e8603c" />
                </span>
                <span class="post__author-meta">{{ post.author.role }} · {{ post.location }}</span>
              </div>
              <UiTag :tone="statusMeta(post.status).tone" size="sm" dot>{{ statusMeta(post.status).label }}</UiTag>
            </div>

            <p class="post__content">{{ post.content }}</p>

            <div class="post__meta">
              <span class="post__meta-item"><UiIcon name="star" :size="12" />{{ post.likes }}</span>
              <span class="post__meta-item"><UiIcon name="message" :size="12" />{{ post.commentCount }}</span>
              <span class="post__time">{{ post.time.slice(5, 16) }}</span>
              <UiTag v-if="post.recommended" tone="coral" size="sm">推荐</UiTag>
            </div>

            <div class="post__actions">
              <template v-if="post.status === 'pending'">
                <UiButton variant="soft" size="sm" @click="approve(post)">通过</UiButton>
                <UiButton variant="secondary" size="sm" @click="openReason(post, 'rejected')">驳回</UiButton>
              </template>
              <template v-else-if="post.status === 'published'">
                <UiButton variant="ghost" size="sm" @click="toggleRecommend(post)">
                  {{ post.recommended ? '取消推荐' : '设为推荐' }}
                </UiButton>
                <UiButton variant="secondary" size="sm" @click="openReason(post, 'hidden')">隐藏</UiButton>
              </template>
              <template v-else>
                <UiButton variant="soft" size="sm" @click="restore(post)">恢复展示</UiButton>
              </template>
              <UiButton variant="ghost" size="sm" class="post__detail" @click="openDetail(post)">
                查看<UiIcon name="chevron-right" :size="11" />
              </UiButton>
            </div>
          </div>
        </article>

        <UiEmpty v-if="!filtered.length" icon="message" title="没有匹配的内容" class="post-empty" />
      </div>
    </section>

    <UiDrawer
      v-model="drawerOpen"
      title="动态详情"
      eyebrow="Post Detail"
      :subtitle="selected?.time"
      :width="560"
    >
      <template v-if="selected">
        <div class="detail-author">
          <UiAvatar :src="selected.author.avatar" :name="selected.author.name" :size="40" />
          <div class="detail-author__body">
            <p class="detail-author__name">
              {{ selected.author.name }}
              <UiTag tone="gray" size="sm">{{ selected.author.role }}</UiTag>
              <UiTag :tone="statusMeta(selected.status).tone" size="sm" dot>{{ statusMeta(selected.status).label }}</UiTag>
            </p>
            <p class="detail-author__meta">{{ selected.location }} · {{ selected.time }}</p>
          </div>
        </div>

        <p class="detail-content">{{ selected.content }}</p>

        <div class="detail-images" :class="`is-${Math.min(selected.images.length, 3)}`">
          <img v-for="(image, index) in selected.images" :key="index" :src="image" :alt="selected.content" />
        </div>

        <div class="detail-stats">
          <div><span class="num">{{ selected.likes }}</span><span>点赞</span></div>
          <div><span class="num">{{ selected.commentCount }}</span><span>评论</span></div>
          <div><span class="num">{{ selected.reports }}</span><span>举报</span></div>
        </div>

        <div v-if="selected.reports" class="alert">
          <UiIcon name="alert" :size="15" color="#a8342d" />
          <div>
            <p class="alert__title">举报信息</p>
            <p class="alert__text">{{ selected.reportReason }}</p>
          </div>
        </div>

        <div v-if="linkedGoods" class="linked">
          <p class="linked__label">关联服务</p>
          <div class="linked__item">
            <img :src="linkedGoods.cover" :alt="linkedGoods.title" />
            <div>
              <p class="linked__title">{{ linkedGoods.title }}</p>
              <p class="linked__meta">{{ formatMoney(linkedGoods.price) }} {{ linkedGoods.unit }}</p>
            </div>
          </div>
        </div>
      </template>

      <template #footer>
        <template v-if="selected && selected.status === 'pending'">
          <UiButton variant="danger" @click="openReason(selected, 'rejected')">驳回内容</UiButton>
          <UiButton variant="primary" @click="approve(selected)">通过审核</UiButton>
        </template>
        <template v-else>
          <UiButton variant="secondary" @click="drawerOpen = false">关闭</UiButton>
          <UiButton
            v-if="selected && selected.status === 'published'"
            variant="danger"
            @click="openReason(selected, 'hidden')"
          >隐藏内容</UiButton>
          <UiButton v-else variant="primary" @click="restore(selected)">恢复展示</UiButton>
        </template>
      </template>
    </UiDrawer>

    <UiModal
      v-model="reasonOpen"
      :title="reasonType === 'hidden' ? '隐藏社区内容' : '驳回社区内容'"
      :subtitle="reasonType === 'hidden' ? '隐藏后内容仅作者本人可见' : '驳回后作者可修改后重新提交'"
      :width="460"
    >
      <div class="reason-form">
        <div class="quick-reasons">
          <button v-for="item in quickReasons" :key="item" class="quick-reason" @click="reasonText = item">
            {{ item }}
          </button>
        </div>
        <textarea v-model="reasonText" class="textarea" rows="3" placeholder="请填写处理原因..." />
        <p v-if="reasonError" class="reason-error">{{ reasonError }}</p>
      </div>
      <template #footer>
        <UiButton variant="secondary" @click="reasonOpen = false">取消</UiButton>
        <UiButton variant="danger-solid" @click="confirmReason">确认{{ reasonType === 'hidden' ? '隐藏' : '驳回' }}</UiButton>
      </template>
    </UiModal>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'
import PageHeader from '@/components/ui/PageHeader.vue'
import UiButton from '@/components/ui/UiButton.vue'
import UiIcon from '@/components/ui/UiIcon.vue'
import UiTag from '@/components/ui/UiTag.vue'
import UiAvatar from '@/components/ui/UiAvatar.vue'
import UiTabs from '@/components/ui/UiTabs.vue'
import UiDrawer from '@/components/ui/UiDrawer.vue'
import UiModal from '@/components/ui/UiModal.vue'
import UiEmpty from '@/components/ui/UiEmpty.vue'
import { db, refreshAll, reviewPost, togglePostRecommend } from '@/store/admin'
import { POST_STATUS } from '@/constants/status'
import { formatMoney } from '@/utils/format'
import { toast } from '@/store/ui'

const tab = ref('all')
const keyword = ref('')
const city = ref('all')
const drawerOpen = ref(false)
const selectedId = ref('')
const reasonOpen = ref(false)
const reasonType = ref('hidden')
const reasonText = ref('')
const reasonError = ref('')
const pendingActionId = ref('')

const quickReasons = [
  '内容与旅行体验无关，疑似广告',
  '包含外部联系方式或引流信息',
  '图片涉嫌搬运，缺少原创说明',
  '内容含不友善或违规表述'
]

const cityOptions = computed(() => db.cities.filter((item) => item.online))

const tabs = computed(() => [
  { key: 'all', label: '全部', count: db.posts.length },
  { key: 'pending', label: '待审核', count: db.posts.filter((item) => item.status === 'pending').length },
  { key: 'published', label: '已发布', count: db.posts.filter((item) => item.status === 'published').length },
  { key: 'hidden', label: '已隐藏', count: db.posts.filter((item) => item.status === 'hidden').length },
  { key: 'rejected', label: '已驳回', count: db.posts.filter((item) => item.status === 'rejected').length }
])

const filtered = computed(() => {
  const text = keyword.value.trim()
  return db.posts.filter((post) => {
    if (tab.value !== 'all' && post.status !== tab.value) return false
    if (city.value !== 'all' && post.city !== city.value) return false
    if (!text) return true
    return post.content.includes(text) || post.author.name.includes(text)
  })
})

const selected = computed(() => db.posts.find((item) => item.id === selectedId.value) || null)
const linkedGoods = computed(() => (selected.value?.goodsId ? db.goods.find((item) => item.id === selected.value.goodsId) : null))

function statusMeta(status) {
  return POST_STATUS[status] || POST_STATUS.pending
}

function openDetail(post) {
  selectedId.value = post.id
  drawerOpen.value = true
}

function approve(post) {
  reviewPost(post.id, 'published')
  toast('内容已通过审核')
}

function restore(post) {
  reviewPost(post.id, 'published')
  toast('内容已恢复展示')
}

function toggleRecommend(post) {
  togglePostRecommend(post.id)
  toast(post.recommended ? '已设为社区推荐' : '已取消推荐')
}

function openReason(post, type) {
  pendingActionId.value = post.id
  reasonType.value = type
  reasonText.value = ''
  reasonError.value = ''
  reasonOpen.value = true
}

function confirmReason() {
  if (!reasonText.value.trim()) {
    reasonError.value = '请填写处理原因'
    return
  }
  reviewPost(pendingActionId.value, reasonType.value, reasonText.value.trim())
  reasonOpen.value = false
  toast(reasonType.value === 'hidden' ? '内容已隐藏' : '内容已驳回', 'info')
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
  width: 240px;
}

.toolbar__select {
  width: 120px;
}

.toolbar__spacer {
  flex: 1;
}

.toolbar__count {
  font-size: 11.5px;
  color: var(--faint);
}

.toolbar__count b {
  color: var(--ink-2);
}

.post-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 14px;
  padding: 4px 20px 20px;
}

.post {
  border: 1px solid var(--line);
  border-radius: 14px;
  overflow: hidden;
  background: #fff;
  display: flex;
  flex-direction: column;
  transition: box-shadow 0.18s ease, transform 0.18s ease;
}

.post:hover {
  transform: translateY(-2px);
  box-shadow: 0 16px 36px -24px rgba(72, 52, 34, 0.5);
}

.post__media {
  position: relative;
  display: grid;
  gap: 1px;
  height: 148px;
  background: var(--surface-alt);
  overflow: hidden;
}

.post__media.is-1 {
  grid-template-columns: 1fr;
}

.post__media.is-2 {
  grid-template-columns: 1fr 1fr;
}

.post__media.is-3 {
  grid-template-columns: 1.6fr 1fr;
  grid-template-rows: 1fr 1fr;
}

.post__media.is-3 img:first-child {
  grid-row: span 2;
}

.post__media img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}

.post__more {
  position: absolute;
  right: 8px;
  bottom: 8px;
  background: rgba(30, 24, 18, 0.6);
  color: #fff;
  font-size: 10px;
  padding: 2px 7px;
  border-radius: 999px;
  backdrop-filter: blur(4px);
}

.post__report {
  position: absolute;
  left: 8px;
  top: 8px;
  display: inline-flex;
  align-items: center;
  gap: 4px;
  background: rgba(184, 50, 43, 0.88);
  color: #fff;
  font-size: 10px;
  padding: 3px 8px;
  border-radius: 999px;
}

.post__body {
  padding: 12px 13px 11px;
  display: flex;
  flex-direction: column;
  flex: 1;
}

.post__author {
  display: flex;
  align-items: center;
  gap: 8px;
}

.post__author-body {
  display: flex;
  flex-direction: column;
  min-width: 0;
  flex: 1;
}

.post__author-name {
  display: flex;
  align-items: center;
  gap: 3px;
  font-size: 12px;
  font-weight: 500;
  line-height: 1.4;
}

.post__author-meta {
  font-size: 10px;
  color: var(--faint);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.post__content {
  margin-top: 8px;
  font-size: 12px;
  color: var(--ink-2);
  line-height: 1.7;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  min-height: 41px;
}

.post__meta {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-top: 8px;
  font-size: 10.5px;
  color: var(--faint);
}

.post__meta-item {
  display: inline-flex;
  align-items: center;
  gap: 3px;
}

.post__time {
  margin-left: auto;
}

.post__actions {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-top: 10px;
  padding-top: 10px;
  border-top: 1px solid var(--line-soft);
}

.post__detail {
  margin-left: auto;
}

.post-empty {
  grid-column: 1 / -1;
  border: 1px dashed var(--line);
  border-radius: 14px;
}

/* 抽屉 */
.detail-author {
  display: flex;
  gap: 11px;
  align-items: center;
}

.detail-author__body {
  flex: 1;
}

.detail-author__name {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13.5px;
  font-weight: 600;
}

.detail-author__meta {
  font-size: 11px;
  color: var(--faint);
  margin-top: 2px;
}

.detail-content {
  margin-top: 16px;
  font-size: 13px;
  line-height: 1.85;
  color: var(--ink-2);
}

.detail-images {
  display: grid;
  gap: 6px;
  margin-top: 14px;
}

.detail-images.is-1 {
  grid-template-columns: 1fr;
}

.detail-images.is-2 {
  grid-template-columns: 1fr 1fr;
}

.detail-images.is-3 {
  grid-template-columns: repeat(3, 1fr);
}

.detail-images img {
  width: 100%;
  height: 150px;
  object-fit: cover;
  border-radius: 11px;
  background: var(--surface-alt);
}

.detail-stats {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  margin-top: 16px;
  border: 1px solid var(--line);
  border-radius: 12px;
  overflow: hidden;
}

.detail-stats > div {
  padding: 11px;
  text-align: center;
  border-right: 1px solid var(--line);
  display: flex;
  flex-direction: column;
  gap: 1px;
}

.detail-stats > div:last-child {
  border-right: none;
}

.detail-stats .num {
  font-size: 16px;
  font-weight: 600;
}

.detail-stats span:last-child {
  font-size: 10px;
  color: var(--faint);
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

.linked {
  margin-top: 18px;
}

.linked__label {
  font-size: 11px;
  color: var(--muted);
  margin-bottom: 7px;
}

.linked__item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 9px;
  border-radius: 11px;
  border: 1px solid var(--line);
  background: var(--surface-alt);
}

.linked__item img {
  width: 42px;
  height: 42px;
  border-radius: 9px;
  object-fit: cover;
}

.linked__title {
  font-size: 12px;
  color: var(--ink);
}

.linked__meta {
  font-size: 10.5px;
  color: var(--faint);
}

.reason-form {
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

.reason-error {
  font-size: 11px;
  color: var(--danger);
}

@media (max-width: 1300px) {
  .post-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 820px) {
  .post-grid {
    grid-template-columns: minmax(0, 1fr);
  }

  .toolbar__search {
    width: 100%;
  }

  .post__media {
    height: 180px;
  }
}
</style>
