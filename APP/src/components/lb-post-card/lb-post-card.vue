<template>
  <view class="post" @tap="$emit('tap', post)">
    <view class="post__head">
      <lb-avatar :src="post.author.avatar" :name="post.author.name" :size="76" />
      <view class="post__author">
        <view class="post__name-row">
          <text class="post__name">{{ post.author.name }}</text>
          <view v-if="post.author.role === '地陪'" class="post__role">
            <lb-icon name="shield" :size="19" color="var(--brand-primary)" />
            <text>地陪</text>
          </view>
          <text v-else class="post__role post__role--tourist">游客</text>
        </view>
        <text class="post__meta">{{ timeAgo(post.time) }} · {{ post.location || post.city }}</text>
      </view>
      <view class="post__more" @tap.stop="noop">
        <lb-icon name="sliders" :size="30" color="#B7AFA4" />
      </view>
    </view>

    <text class="post__content" :class="{ 'post__content--compact': compact }">{{ post.content }}</text>

    <view v-if="post.images && post.images.length" class="post__images" :class="`post__images--${Math.min(post.images.length, 3)}`">
      <view
        v-for="(src, index) in post.images.slice(0, 3)"
        :key="index"
        class="post__image-wrap"
        @tap.stop="preview(index)"
      >
        <image class="post__image" :src="src" mode="aspectFill" />
        <view v-if="index === 2 && post.images.length > 3" class="post__more-count">
          +{{ post.images.length - 3 }}
        </view>
      </view>
    </view>

    <view v-if="goods" class="post__goods" @tap.stop="$emit('goods', goods)">
      <image class="post__goods-cover" :src="goods.cover" mode="aspectFill" />
      <view class="post__goods-body">
        <text class="post__goods-title">{{ goods.title }}</text>
        <view class="post__goods-bottom">
          <view class="post__goods-price">
            <text class="currency">¥</text>
            <text>{{ goods.price }}</text>
            <text class="unit">{{ goods.unit }}</text>
          </view>
          <view class="post__goods-link">
            <text>查看服务</text>
            <lb-icon name="chevron-right" :size="20" color="var(--brand-primary)" />
          </view>
        </view>
      </view>
    </view>

    <view class="post__foot">
      <view class="post__action" @tap.stop="$emit('like', post)">
        <lb-icon
          :name="post.liked ? 'heart-fill' : 'heart'"
          :size="32"
          :color="post.liked ? '#E8603C' : '#8C847A'"
        />
        <text :class="{ 'is-liked': post.liked }">{{ post.likes }}</text>
      </view>
      <view class="post__action" @tap.stop="$emit('comment', post)">
        <lb-icon name="comment" :size="31" color="#8C847A" />
        <text>{{ commentCount }}</text>
      </view>
      <view class="post__action" @tap.stop="noop">
        <lb-icon name="share" :size="29" color="#8C847A" />
      </view>
    </view>
  </view>
</template>

<script setup>
import { computed } from 'vue'
import { goodsStore } from '@/store/goods'
import { timeAgo } from '@/utils/format'

const props = defineProps({
  post: { type: Object, required: true },
  compact: { type: Boolean, default: false }
})

defineEmits(['tap', 'like', 'comment', 'goods'])

const goods = computed(() => {
  if (!props.post.goodsId) return null
  return goodsStore.list.find((item) => item.id === props.post.goodsId) || null
})

const commentCount = computed(() => {
  const comments = props.post.comments || []
  return comments.reduce((sum, item) => sum + 1 + (item.replies ? item.replies.length : 0), 0)
})

function preview(index) {
  uni.previewImage({
    urls: props.post.images,
    current: props.post.images[index]
  })
}

function noop() {}
</script>

<style lang="scss" scoped>
.post {
  background: $color-surface;
  border-radius: $radius-lg;
  padding: 28rpx;
  box-shadow: $shadow-card;

  &__head {
    display: flex;
    align-items: center;
    gap: 18rpx;
  }

  &__author {
    flex: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 4rpx;
  }

  &__name-row {
    display: flex;
    align-items: center;
    gap: 10rpx;
  }

  &__name {
    font-size: 28rpx;
    font-weight: 600;
    color: $color-ink;
    max-width: 300rpx;
    overflow: hidden;
    white-space: nowrap;
    text-overflow: ellipsis;
  }

  &__role {
    display: flex;
    align-items: center;
    gap: 4rpx;
    height: 34rpx;
    padding: 0 12rpx;
    border-radius: $radius-pill;
    background: var(--brand-soft, #fdeee8);
    color: var(--brand-primary);
    font-size: 19rpx;
    font-weight: 500;

    &--tourist {
      background: #f2eee8;
      color: $color-muted;
    }
  }

  &__meta {
    font-size: 21rpx;
    color: $color-faint;
  }

  &__more {
    width: 48rpx;
    height: 48rpx;
    display: flex;
    align-items: center;
    justify-content: flex-end;
  }

  &__content {
    display: block;
    margin-top: 20rpx;
    font-size: 28rpx;
    line-height: 1.68;
    color: $color-ink-2;
    letter-spacing: 0.2rpx;

    &--compact {
      display: -webkit-box;
      -webkit-box-orient: vertical;
      -webkit-line-clamp: 2;
      overflow: hidden;
    }
  }

  &__images {
    display: flex;
    gap: 12rpx;
    margin-top: 20rpx;
  }

  &__image-wrap {
    position: relative;
    overflow: hidden;
    border-radius: 18rpx;
    background: $color-surface-alt;
  }

  &__images--1 &__image-wrap {
    width: 100%;
    height: 400rpx;
  }

  &__images--2 &__image-wrap {
    width: calc((100% - 12rpx) / 2);
    height: 256rpx;
  }

  &__images--3 &__image-wrap {
    width: calc((100% - 24rpx) / 3);
    height: 208rpx;
  }

  &__image {
    width: 100%;
    height: 100%;
  }

  &__more-count {
    position: absolute;
    top: 0;
    right: 0;
    bottom: 0;
    left: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    background: rgba(28, 23, 18, 0.48);
    color: #fff;
    font-size: 36rpx;
    font-weight: 600;
  }

  &__goods {
    display: flex;
    gap: 16rpx;
    margin-top: 22rpx;
    padding: 14rpx;
    border-radius: $radius-md;
    background: $color-surface-alt;
    border: 1rpx solid #f3ece3;
  }

  &__goods-cover {
    width: 116rpx;
    height: 116rpx;
    border-radius: 14rpx;
    flex-shrink: 0;
  }

  &__goods-body {
    flex: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    padding: 4rpx 0;
  }

  &__goods-title {
    font-size: 26rpx;
    font-weight: 500;
    color: $color-ink;
    overflow: hidden;
    white-space: nowrap;
    text-overflow: ellipsis;
  }

  &__goods-bottom {
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
  }

  &__goods-price {
    color: var(--brand-primary);
    font-size: 29rpx;
    font-weight: 700;

    .currency {
      font-size: 20rpx;
      margin-right: 2rpx;
    }

    .unit {
      font-size: 19rpx;
      font-weight: 400;
      color: $color-faint;
      margin-left: 2rpx;
    }
  }

  &__goods-link {
    display: flex;
    align-items: center;
    color: var(--brand-primary);
    font-size: 21rpx;
  }

  &__foot {
    display: flex;
    align-items: center;
    gap: 54rpx;
    margin-top: 22rpx;
    padding-top: 18rpx;
    border-top: 1rpx solid $color-line;
  }

  &__action {
    display: flex;
    align-items: center;
    gap: 8rpx;
    font-size: 23rpx;
    color: $color-muted;

    .is-liked {
      color: var(--brand-primary);
    }
  }
}
</style>
