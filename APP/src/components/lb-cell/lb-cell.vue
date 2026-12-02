<template>
  <view class="lb-cell" hover-class="lb-cell--hover" :hover-stay-time="60" @tap="$emit('tap')">
    <view v-if="icon" class="lb-cell__icon">
      <lb-icon :name="icon" :size="36" :color="iconColor" />
    </view>
    <view class="lb-cell__body">
      <text class="lb-cell__title">{{ title }}</text>
      <text v-if="desc" class="lb-cell__desc">{{ desc }}</text>
    </view>
    <text v-if="value" class="lb-cell__value">{{ value }}</text>
    <slot name="right" />
    <lb-icon v-if="arrow" name="chevron-right" :size="26" color="#B7AFA4" />
  </view>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  title: { type: String, default: '' },
  desc: { type: String, default: '' },
  value: { type: [String, Number], default: '' },
  icon: { type: String, default: '' },
  arrow: { type: Boolean, default: true }
})

defineEmits(['tap'])

const iconColor = computed(() => 'var(--brand-primary)')
</script>

<style lang="scss" scoped>
.lb-cell {
  display: flex;
  align-items: center;
  gap: 20rpx;
  padding: 26rpx 0;
  position: relative;

  &::after {
    content: '';
    position: absolute;
    left: 56rpx;
    right: 0;
    bottom: 0;
    height: 1px;
    background: $color-line;
    transform: scaleY(0.5);
  }

  &:last-child::after {
    display: none;
  }

  &--hover {
    opacity: 0.7;
  }

  &__icon {
    width: 56rpx;
    height: 56rpx;
    border-radius: 18rpx;
    background: var(--brand-soft, #fdeee8);
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }

  &__body {
    flex: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 4rpx;
  }

  &__title {
    font-size: 29rpx;
    color: $color-ink;
    font-weight: 500;
  }

  &__desc {
    font-size: 22rpx;
    color: $color-faint;
  }

  &__value {
    font-size: 25rpx;
    color: $color-muted;
    max-width: 320rpx;
    overflow: hidden;
    white-space: nowrap;
    text-overflow: ellipsis;
  }
}
</style>
