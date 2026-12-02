<template>
  <view class="goods" :class="`goods--${layout}`" @tap="$emit('tap', goods)">
    <view class="goods__cover-wrap">
      <image class="goods__cover" :src="goods.cover" mode="aspectFill" />
      <view class="goods__type">{{ goods.type }}</view>
      <view v-if="showDistance" class="goods__distance">
        <lb-icon name="navigation" :size="18" color="#FFFFFF" />
        <text>{{ goods.distance }}</text>
      </view>
    </view>
    <view class="goods__body">
      <text class="goods__title">{{ goods.title }}</text>
      <view class="goods__guide">
        <lb-avatar :src="guide.avatar" :name="guide.name" :size="32" />
        <text class="goods__guide-name">{{ guide.name }}</text>
        <view class="goods__rating">
          <lb-icon name="star-fill" :size="20" color="#DFA54C" />
          <text>{{ goods.rating }}</text>
        </view>
      </view>
      <view class="goods__bottom">
        <view class="goods__price">
          <text class="currency">¥</text>
          <text class="num">{{ goods.price }}</text>
          <text class="unit">{{ goods.unit }}</text>
        </view>
        <text class="goods__sold">已售 {{ goods.sold }}</text>
      </view>
    </view>
  </view>
</template>

<script setup>
import { computed } from 'vue'
import { findGuide } from '@/store/catalog'

const props = defineProps({
  goods: { type: Object, required: true },
  layout: { type: String, default: 'grid' },
  showDistance: { type: Boolean, default: true }
})

defineEmits(['tap'])

const guide = computed(() => findGuide(props.goods.guideId))
</script>

<style lang="scss" scoped>
.goods {
  background: $color-surface;
  border-radius: $radius-lg;
  overflow: hidden;
  box-shadow: $shadow-card;

  &__cover-wrap {
    position: relative;
    overflow: hidden;
    background: $color-surface-alt;
  }

  &__cover {
    width: 100%;
    height: 100%;
  }

  &__type {
    position: absolute;
    left: 14rpx;
    top: 14rpx;
    height: 38rpx;
    padding: 0 14rpx;
    border-radius: $radius-pill;
    background: rgba(255, 255, 255, 0.9);
    backdrop-filter: blur(8rpx);
    color: $color-ink-2;
    font-size: 20rpx;
    line-height: 38rpx;
  }

  &__distance {
    position: absolute;
    right: 14rpx;
    bottom: 12rpx;
    display: flex;
    align-items: center;
    gap: 4rpx;
    height: 36rpx;
    padding: 0 12rpx;
    border-radius: $radius-pill;
    background: rgba(28, 23, 18, 0.45);
    backdrop-filter: blur(6rpx);
    color: #fff;
    font-size: 19rpx;
  }

  &__body {
    padding: 20rpx 22rpx 22rpx;
    display: flex;
    flex-direction: column;
    gap: 14rpx;
  }

  &__title {
    font-size: 28rpx;
    font-weight: 600;
    line-height: 1.4;
    color: $color-ink;
    display: -webkit-box;
    -webkit-box-orient: vertical;
    -webkit-line-clamp: 2;
    overflow: hidden;
  }

  &__guide {
    display: flex;
    align-items: center;
    gap: 8rpx;
  }

  &__guide-name {
    font-size: 21rpx;
    color: $color-muted;
  }

  &__rating {
    margin-left: auto;
    display: flex;
    align-items: center;
    gap: 3rpx;
    font-size: 21rpx;
    color: #9a6a1c;
    font-weight: 600;
  }

  &__bottom {
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
  }

  &__price {
    display: flex;
    align-items: baseline;
    color: var(--brand-primary);
    font-weight: 700;

    .currency {
      font-size: 21rpx;
    }

    .num {
      font-size: 36rpx;
      letter-spacing: -0.5rpx;
    }

    .unit {
      font-size: 19rpx;
      font-weight: 400;
      color: $color-faint;
      margin-left: 4rpx;
    }
  }

  &__sold {
    font-size: 20rpx;
    color: $color-faint;
  }

  /* 横向滚动卡片 */
  &--grid {
    width: 380rpx;
    flex-shrink: 0;

    .goods__cover-wrap {
      height: 264rpx;
    }
  }

  /* 列表行卡片 */
  &--row {
    display: flex;
    padding: 18rpx;
    gap: 20rpx;

    .goods__cover-wrap {
      width: 200rpx;
      height: 200rpx;
      border-radius: $radius-md;
      flex-shrink: 0;
    }

    .goods__body {
      flex: 1;
      min-width: 0;
      padding: 2rpx 0;
      justify-content: space-between;
    }
  }
}
</style>
