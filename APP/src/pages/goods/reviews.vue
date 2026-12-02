<template>
  <view class="page" :style="themeVars">
    <view class="summary">
      <view class="summary__score">
        <text class="summary__num">{{ average }}</text>
        <lb-stars :value="Number(average)" :size="24" />
        <text class="summary__total">共 {{ reviews.length }} 条评价</text>
      </view>
      <view class="summary__stats">
        <view class="summary__stat">
          <text class="summary__stat-value">{{ goodRate }}%</text>
          <text class="summary__stat-label">好评率</text>
        </view>
        <view class="summary__stat">
          <text class="summary__stat-value">{{ counts.all }}</text>
          <text class="summary__stat-label">全部</text>
        </view>
      </view>
    </view>

    <view class="filters">
      <view
        v-for="item in filters"
        :key="item.key"
        class="filter"
        :class="{ 'is-active': tab === item.key }"
        @tap="tab = item.key"
      >
        {{ item.label }}<text v-if="counts[item.key]" class="filter__count">{{ counts[item.key] }}</text>
      </view>
    </view>

    <view class="list">
      <view v-for="item in visibleReviews" :key="item.id" class="review">
        <view class="review__head">
          <lb-avatar :src="item.avatar" :name="item.name" :size="64" />
          <view class="review__user">
            <text class="review__name">{{ item.name }}</text>
            <lb-stars :value="item.rating" :size="19" />
          </view>
          <text class="review__time">{{ String(item.time).slice(0, 10) }}</text>
        </view>
        <text class="review__content">{{ item.content }}</text>
        <view v-if="item.tags && item.tags.length" class="review__tags">
          <lb-tag v-for="tag in item.tags" :key="tag" type="outline" size="sm">{{ tag }}</lb-tag>
        </view>

        <view v-if="item.reply" class="review__reply">
          <text class="review__reply-label">商家回复</text>
          <text class="review__reply-text">{{ item.reply }}</text>
        </view>
        <view v-else-if="canReply" class="review__actions">
          <text class="review__reply-btn" @tap="startReply(item)">回复这条评价</text>
        </view>

        <view v-if="replyingId === item.id" class="review__editor">
          <textarea
            v-model="replyText"
            class="review__textarea"
            maxlength="500"
            placeholder="回复会展示在评价下方，并通知用户"
          />
          <view class="review__editor-actions">
            <text class="review__cancel" @tap="cancelReply">取消</text>
            <lb-button size="sm" :loading="replyLoading" @tap="submitReply(item)">提交回复</lb-button>
          </view>
        </view>
      </view>

      <lb-empty
        v-if="!visibleReviews.length"
        icon="message"
        title="暂无评价"
        desc="完成服务后，你的评价会出现在这里"
      />
    </view>

    <view class="bottom-space" />
  </view>
</template>

<script setup>
import { computed, ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { themeVars } from '@/store/app'
import { findGoods, loadGoodsDetail, loadGoodsReviews } from '@/store/goods'
import { isGuide, userStore } from '@/store/user'
import { post } from '@/utils/request'
import { toast } from '@/utils/format'

const reviews = ref([])
const tab = ref('all')
const goodsId = ref('')
const replyingId = ref('')
const replyText = ref('')
const replyLoading = ref(false)

const canReply = computed(() => {
  const goods = findGoods(goodsId.value)
  return isGuide.value && !!goods && goods.guideId === userStore.guideId
})

const filters = [
  { key: 'all', label: '全部' },
  { key: 'good', label: '好评' },
  { key: 'mid', label: '中评' },
  { key: 'bad', label: '差评' }
]

const counts = computed(() => ({
  all: reviews.value.length,
  good: reviews.value.filter((item) => item.rating >= 4).length,
  mid: reviews.value.filter((item) => item.rating === 3).length,
  bad: reviews.value.filter((item) => item.rating <= 2).length
}))

const average = computed(() => {
  if (!reviews.value.length) return '0.0'
  const total = reviews.value.reduce((sum, item) => sum + Number(item.rating || 0), 0)
  return (total / reviews.value.length).toFixed(1)
})

const goodRate = computed(() => {
  if (!reviews.value.length) return 0
  return Math.round((counts.value.good / reviews.value.length) * 100)
})

const visibleReviews = computed(() => {
  if (tab.value === 'good') return reviews.value.filter((item) => item.rating >= 4)
  if (tab.value === 'mid') return reviews.value.filter((item) => item.rating === 3)
  if (tab.value === 'bad') return reviews.value.filter((item) => item.rating <= 2)
  return reviews.value
})

onLoad(async (options) => {
  goodsId.value = options.id || ''
  if (!goodsId.value) return
  try {
    const list = await loadGoodsReviews(goodsId.value)
    reviews.value = Array.isArray(list) ? list : []
    if (isGuide.value) await loadGoodsDetail(goodsId.value)
  } catch (error) {
    toast(error.message)
  }
})

function startReply(item) {
  replyingId.value = item.id
  replyText.value = ''
}

function cancelReply() {
  replyingId.value = ''
  replyText.value = ''
}

async function submitReply(item) {
  const content = replyText.value.trim()
  if (!content) {
    toast('请填写回复内容')
    return
  }
  if (replyLoading.value) return
  replyLoading.value = true
  try {
    const updated = await post(`/api/reviews/${item.id}/reply`, { content })
    const index = reviews.value.findIndex((row) => row.id === item.id)
    if (index > -1) reviews.value.splice(index, 1, updated)
    cancelReply()
    toast('回复已发布')
  } catch (error) {
    toast(error.message)
  } finally {
    replyLoading.value = false
  }
}
</script>

<style lang="scss" scoped>
.page {
  padding: 24rpx 32rpx 0;
}

.summary {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20rpx;
  padding: 28rpx;
  border-radius: $radius-lg;
  background: $color-surface;
  box-shadow: $shadow-card;

  &__score {
    display: flex;
    flex-direction: column;
    gap: 8rpx;
  }

  &__num {
    font-size: 56rpx;
    font-weight: 800;
    color: $color-ink;
    line-height: 1.1;
  }

  &__total {
    font-size: 20rpx;
    color: $color-faint;
  }

  &__stats {
    display: flex;
    gap: 40rpx;
  }

  &__stat {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 6rpx;
  }

  &__stat-value {
    font-size: 30rpx;
    font-weight: 700;
    color: var(--brand-primary);
  }

  &__stat-label {
    font-size: 19rpx;
    color: $color-faint;
  }
}

.filters {
  display: flex;
  gap: 14rpx;
  margin-top: 24rpx;
}

.filter {
  display: flex;
  align-items: center;
  gap: 6rpx;
  height: 60rpx;
  padding: 0 26rpx;
  border-radius: $radius-pill;
  background: $color-surface;
  font-size: 22rpx;
  color: $color-ink-2;

  &.is-active {
    background: var(--brand-primary);
    color: #fff;
    font-weight: 600;
  }

  &__count {
    font-size: 18rpx;
    opacity: 0.7;
  }
}

.list {
  margin-top: 20rpx;
  padding: 4rpx 24rpx;
  border-radius: $radius-lg;
  background: $color-surface;
  box-shadow: $shadow-card;
}

.review {
  padding: 26rpx 0;
  border-bottom: 1rpx solid $color-line;

  &:last-child {
    border-bottom: none;
  }

  &__head {
    display: flex;
    align-items: center;
    gap: 14rpx;
  }

  &__user {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 4rpx;
  }

  &__name {
    font-size: 24rpx;
    font-weight: 600;
    color: $color-ink;
  }

  &__time {
    font-size: 19rpx;
    color: $color-faint;
  }

  &__content {
    display: block;
    margin-top: 16rpx;
    font-size: 23rpx;
    line-height: 1.7;
    color: $color-ink-2;
  }

  &__tags {
    display: flex;
    flex-wrap: wrap;
    gap: 10rpx;
    margin-top: 14rpx;
  }

  &__reply {
    margin-top: 16rpx;
    padding: 16rpx 18rpx;
    border-radius: $radius-sm;
    background: var(--brand-soft, #fdeee8);
    display: flex;
    flex-direction: column;
    gap: 6rpx;
  }

  &__reply-label {
    font-size: 19rpx;
    color: var(--brand-primary);
    font-weight: 600;
  }

  &__reply-text {
    font-size: 23rpx;
    line-height: 1.6;
    color: $color-ink-2;
  }

  &__actions {
    margin-top: 12rpx;
    display: flex;
    justify-content: flex-end;
  }

  &__reply-btn {
    font-size: 22rpx;
    color: var(--brand-primary);
    padding: 6rpx 4rpx;
  }

  &__editor {
    margin-top: 14rpx;
    display: flex;
    flex-direction: column;
    gap: 12rpx;
  }

  &__textarea {
    width: 100%;
    min-height: 150rpx;
    padding: 16rpx;
    border-radius: $radius-sm;
    background: $color-surface-alt;
    border: 1rpx solid $color-line;
    font-size: 24rpx;
    line-height: 1.6;
    box-sizing: border-box;
  }

  &__editor-actions {
    display: flex;
    align-items: center;
    justify-content: flex-end;
    gap: 20rpx;
  }

  &__cancel {
    font-size: 22rpx;
    color: $color-muted;
  }
}

.bottom-space {
  height: 50rpx;
}
</style>
