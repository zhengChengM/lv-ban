<template>
  <view class="lb-head">
    <view class="lb-head__main">
      <text class="lb-head__title">{{ title }}</text>
      <text v-if="sub" class="lb-head__sub">{{ sub }}</text>
    </view>
    <view v-if="more" class="lb-head__more" @tap="$emit('more')">
      <text class="lb-head__more-text">{{ more }}</text>
      <lb-icon name="chevron-right" :size="22" color="#8C847A" />
    </view>
  </view>
</template>

<script setup>
defineProps({
  title: { type: String, default: '' },
  sub: { type: String, default: '' },
  more: { type: String, default: '' }
})

defineEmits(['more'])
</script>

<style lang="scss" scoped>
.lb-head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 24rpx;

  &__main {
    display: flex;
    align-items: baseline;
    gap: 16rpx;
    min-width: 0;
  }

  &__title {
    position: relative;
    padding-left: 20rpx;
    font-size: 34rpx;
    font-weight: 700;
    letter-spacing: 1rpx;
    color: $color-ink;

    &::before {
      content: '';
      position: absolute;
      left: 0;
      top: 8rpx;
      bottom: 6rpx;
      width: 6rpx;
      border-radius: $radius-pill;
      background: var(--brand-gradient, linear-gradient(135deg, #f89b70, #e8603c));
    }
  }

  &__sub {
    font-size: 22rpx;
    color: $color-faint;
    white-space: nowrap;
  }

  &__more {
    display: flex;
    align-items: center;
    gap: 2rpx;
    flex-shrink: 0;
  }

  &__more-text {
    font-size: 23rpx;
    color: $color-muted;
  }
}
</style>
