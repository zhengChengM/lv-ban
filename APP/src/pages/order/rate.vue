<template>
  <view class="page" :style="themeVars">
    <block v-if="order">
      <view class="hero">
        <lb-avatar :src="order.guide.avatar" :name="order.guide.name" :size="92" ring />
        <text class="hero__title">这次的服务，感觉如何？</text>
        <text class="hero__desc">{{ order.title }}</text>
      </view>

      <view class="card rating-card">
        <view class="rating-card__score">
          <text class="rating-card__num">{{ rating.toFixed(1) }}</text>
          <text class="rating-card__unit">分</text>
        </view>
        <lb-stars :value="rating" :size="52" :gap="6" editable @change="onRatingChange" />
        <text class="rating-card__label">{{ ratingLabel }}</text>
      </view>

      <view class="card">
        <text class="card__title">哪些地方让你满意？</text>
        <view class="tags">
          <view
            v-for="tag in quickTags"
            :key="tag"
            class="tag"
            :class="{ 'is-active': selectedTags.includes(tag) }"
            @tap="toggleTag(tag)"
          >
            {{ tag }}
          </view>
        </view>
      </view>

      <view class="card">
        <text class="card__title">说说这次体验</text>
        <textarea
          v-model="content"
          name="reviewContent"
          class="textarea"
          placeholder="服务是否专业、行程是否贴心、有没有想推荐给别人的瞬间…"
          placeholder-class="textarea__placeholder"
          maxlength="200"
          :auto-height="true"
        />
        <text class="counter">{{ content.length }}/200</text>
        <view class="photos">
          <lb-image-uploader v-model="images" :max="6" add-text="添加照片" tip="最多 6 张，真实的现场照片更容易帮到其他旅行者" />
        </view>
      </view>

      <view class="bottom-space" />

      <view class="footer">
        <lb-button block size="lg" :loading="submitting" @tap="submit">提交评价</lb-button>
        <text class="footer__tip">评价将公开展示在地陪主页与商品详情页</text>
      </view>
    </block>

    <lb-empty v-else icon="star" title="订单不存在" desc="请返回订单列表重试" action="返回" @action="back" />
  </view>
</template>

<script setup>
import { computed, ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { themeVars } from '@/store/app'
import { findOrder, loadOrder, reviewOrder } from '@/store/order'
import { isGuide } from '@/store/user'
import { toast } from '@/utils/format'

const orderId = ref('')
const rating = ref(5)
const selectedTags = ref([])
const content = ref('')
const submitting = ref(false)
const images = ref([])

const quickTags = ['讲解专业', '行程贴心', '会拍照', '响应及时', '本地感强', '值得推荐']

const labels = ['', '不太满意', '一般', '还不错', '满意', '非常满意']
const ratingLabel = computed(() => labels[Math.round(rating.value)] || '')

const order = computed(() => findOrder(orderId.value))

onLoad(async (options) => {
  orderId.value = options.id || ''
  if (orderId.value) {
    try {
      await loadOrder(orderId.value)
    } catch (err) {
      toast(err.message)
    }
  }
  if (isGuide.value) {
    toast('地陪视角下暂不支持评价')
  }
})

function onRatingChange(value) {
  rating.value = value
}

function toggleTag(tag) {
  const index = selectedTags.value.indexOf(tag)
  if (index > -1) {
    selectedTags.value.splice(index, 1)
  } else {
    selectedTags.value.push(tag)
  }
}

async function submit() {
  if (!order.value) return
  if (isGuide.value) {
    toast('请切换到游客视角进行评价')
    return
  }
  if (!rating.value) {
    toast('请先选择星级评分')
    return
  }
  if (submitting.value) return
  submitting.value = true
  const extra = selectedTags.value.length ? `（${selectedTags.value.join('、')}）` : ''
  try {
    await reviewOrder(order.value.id, {
      rating: rating.value,
      content: (content.value.trim() || '这次体验很满意') + extra,
      images: images.value
    })
    uni.showToast({ title: '评价成功，感谢分享', icon: 'success' })
    setTimeout(() => uni.navigateBack(), 700)
  } catch (err) {
    toast(err.message)
  } finally {
    submitting.value = false
  }
}

function back() {
  uni.navigateBack()
}
</script>

<style lang="scss" scoped>
.page {
  padding: 24rpx 32rpx 0;
}

.hero {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 36rpx 24rpx 30rpx;
  border-radius: $radius-lg;
  background: linear-gradient(160deg, var(--brand-soft, #fdeee8) 0%, #ffffff 80%);
  text-align: center;

  &__title {
    margin-top: 20rpx;
    font-size: 36rpx;
    font-weight: 800;
    color: $color-ink;
  }

  &__desc {
    margin-top: 8rpx;
    font-size: 22rpx;
    color: $color-muted;
  }
}

.card {
  margin-top: 22rpx;
  padding: 28rpx;
  border-radius: $radius-lg;
  background: $color-surface;
  box-shadow: $shadow-card;

  &__title {
    font-size: 28rpx;
    font-weight: 700;
    color: $color-ink;
  }
}

.rating-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 34rpx 28rpx;

  &__score {
    display: flex;
    align-items: baseline;
    gap: 4rpx;
    margin-bottom: 8rpx;
  }

  &__num {
    font-size: 76rpx;
    font-weight: 800;
    color: #DFA54C;
    line-height: 1;
  }

  &__unit {
    font-size: 24rpx;
    color: #DFA54C;
  }

  &__label {
    margin-top: 14rpx;
    font-size: 23rpx;
    color: $color-muted;
  }
}

.tags {
  display: flex;
  flex-wrap: wrap;
  gap: 14rpx;
  margin-top: 20rpx;
}

.tag {
  height: 62rpx;
  padding: 0 26rpx;
  border-radius: $radius-pill;
  background: $color-surface-alt;
  border: 1rpx solid $color-line;
  font-size: 23rpx;
  line-height: 60rpx;
  color: $color-ink-2;

  &.is-active {
    background: var(--brand-soft, #fdeee8);
    border-color: var(--brand-tint, #f8d5c7);
    color: var(--brand-primary);
    font-weight: 500;
  }
}

.textarea {
  width: 100%;
  min-height: 180rpx;
  margin-top: 18rpx;
  padding: 20rpx;
  border-radius: $radius-md;
  background: $color-surface-alt;
  font-size: 25rpx;
  line-height: 1.7;
  color: $color-ink;

  &__placeholder {
    color: $color-faint;
    font-size: 23rpx;
  }
}

.counter {
  display: block;
  text-align: right;
  margin-top: 8rpx;
  font-size: 19rpx;
  color: $color-faint;
}

.bottom-space {
  height: 170rpx;
}

.footer {
  position: fixed;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 60;
  padding: 16rpx 32rpx;
  background: rgba(255, 255, 255, 0.97);
  backdrop-filter: blur(18rpx);
  box-shadow: 0 -8rpx 30rpx rgba(72, 52, 34, 0.07);
  @include safe-bottom(16rpx);

  &__tip {
    display: block;
    margin-top: 10rpx;
    text-align: center;
    font-size: 19rpx;
    color: $color-faint;
  }
}
</style>
