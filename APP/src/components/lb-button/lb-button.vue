<template>
  <view
    class="lb-button"
    :class="[`lb-button--${variant}`, `lb-button--${size}`, { 'is-block': block, 'is-disabled': disabled || loading }]"
    :style="customStyle"
    @tap="handleTap"
  >
    <lb-icon
      v-if="icon && !loading"
      :name="icon"
      :size="iconSize"
      :color="iconColor"
      class="lb-button__icon"
    />
    <view v-if="loading" class="lb-button__spinner" />
    <text class="lb-button__text"><slot /></text>
  </view>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  variant: { type: String, default: 'primary' },
  size: { type: String, default: 'md' },
  block: { type: Boolean, default: false },
  disabled: { type: Boolean, default: false },
  loading: { type: Boolean, default: false },
  icon: { type: String, default: '' },
  iconSize: { type: [Number, String], default: 32 },
  customStyle: { type: String, default: '' }
})

const emit = defineEmits(['tap'])

const iconColor = computed(() => {
  if (['primary', 'danger', 'dark'].includes(props.variant)) return '#FFFFFF'
  if (props.variant === 'soft') return 'var(--brand-primary)'
  return '#4B453D'
})

function handleTap() {
  if (props.disabled || props.loading) return
  emit('tap')
}
</script>

<style lang="scss" scoped>
.lb-button {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 10rpx;
  border-radius: $radius-pill;
  font-weight: 600;
  letter-spacing: 0.5rpx;
  transition: transform 0.16s ease, opacity 0.16s ease;
  white-space: nowrap;

  &:active {
    opacity: 0.86;
    transform: scale(0.985);
  }

  &--sm {
    height: 56rpx;
    padding: 0 24rpx;
    font-size: 24rpx;
  }

  &--md {
    height: 80rpx;
    padding: 0 36rpx;
    font-size: 28rpx;
  }

  &--lg {
    height: 96rpx;
    padding: 0 44rpx;
    font-size: 30rpx;
  }

  &--primary {
    color: #fff;
    background: var(--brand-gradient, linear-gradient(135deg, #f89b70, #e8603c));
    box-shadow: var(--brand-shadow, 0 18rpx 44rpx rgba(200, 74, 42, 0.22));
  }

  &--dark {
    color: #fff;
    background: $color-ink;
    box-shadow: 0 12rpx 30rpx rgba(36, 32, 27, 0.18);
  }

  &--soft {
    color: var(--brand-primary);
    background: var(--brand-soft, #fdeee8);
  }

  &--ghost {
    color: $color-ink;
    background: transparent;
    border: 1.5rpx solid $color-line-strong;
  }

  &--white {
    color: $color-ink;
    background: #fff;
    box-shadow: $shadow-card;
  }

  &--danger {
    color: #fff;
    background: linear-gradient(135deg, #ef6a5f, #d6453d);
    box-shadow: 0 12rpx 30rpx rgba(214, 69, 61, 0.24);
  }

  &.is-block {
    display: flex;
    width: 100%;
  }

  &.is-disabled {
    opacity: 0.42;
    box-shadow: none;
    pointer-events: none;
  }

  &__text {
    line-height: 1;
  }

  &__spinner {
    width: 26rpx;
    height: 26rpx;
    border: 3rpx solid rgba(255, 255, 255, 0.4);
    border-top-color: #fff;
    border-radius: 50%;
    animation: lb-spin 0.7s linear infinite;
  }
}

@keyframes lb-spin {
  to {
    transform: rotate(360deg);
  }
}
</style>
