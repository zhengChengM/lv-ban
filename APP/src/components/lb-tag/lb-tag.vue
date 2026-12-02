<template>
  <view class="lb-tag" :class="[`lb-tag--${type}`, `lb-tag--${size}`]">
    <slot />
  </view>
</template>

<script setup>
defineProps({
  type: { type: String, default: 'soft' },
  size: { type: String, default: 'md' }
})
</script>

<style lang="scss" scoped>
.lb-tag {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border-radius: $radius-pill;
  font-weight: 500;
  white-space: nowrap;
  line-height: 1;

  &--md {
    height: 40rpx;
    padding: 0 16rpx;
    font-size: 22rpx;
  }

  &--sm {
    height: 32rpx;
    padding: 0 12rpx;
    font-size: 20rpx;
  }

  &--soft {
    color: var(--brand-primary);
    background: var(--brand-soft, #fdeee8);
  }

  &--outline {
    color: $color-ink-2;
    border: 1rpx solid $color-line-strong;
    background: transparent;
  }

  &--gold {
    color: #9a6a1c;
    background: #fbf0d9;
  }

  &--ink {
    color: #fff;
    background: rgba(36, 32, 27, 0.72);
    backdrop-filter: blur(6rpx);
  }

  &--success {
    color: $color-success;
    background: #eaf6f0;
  }

  &--danger {
    color: $color-danger;
    background: #fbeceb;
  }
}
</style>
