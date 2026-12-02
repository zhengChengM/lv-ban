<template>
  <scroll-view class="lb-segment" scroll-x :show-scrollbar="false" :enhanced="true">
    <view class="lb-segment__inner">
      <view
        v-for="item in options"
        :key="item.value"
        class="lb-segment__item"
        :class="{ 'is-active': item.value === modelValue }"
        @tap="select(item.value)"
      >
        <view class="lb-segment__label">
          <text>{{ item.label }}</text>
          <text v-if="item.badge" class="lb-segment__badge">{{ item.badge }}</text>
        </view>
        <view class="lb-segment__bar" />
      </view>
    </view>
  </scroll-view>
</template>

<script setup>
const props = defineProps({
  options: { type: Array, default: () => [] },
  modelValue: { type: [String, Number], default: '' }
})

const emit = defineEmits(['update:modelValue', 'change'])

function select(value) {
  if (value === props.modelValue) return
  emit('update:modelValue', value)
  emit('change', value)
}
</script>

<style lang="scss" scoped>
.lb-segment {
  width: 100%;
  white-space: nowrap;

  &__inner {
    display: inline-flex;
    align-items: flex-end;
    gap: 42rpx;
    padding: 0 4rpx;
  }

  &__item {
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 12rpx 2rpx 0;
    flex-shrink: 0;
    transition: opacity 0.16s ease;
  }

  &__label {
    display: flex;
    align-items: center;
    gap: 8rpx;
    font-size: 27rpx;
    color: $color-muted;
    line-height: 1.2;
  }

  &__badge {
    min-width: 26rpx;
    height: 26rpx;
    padding: 0 6rpx;
    border-radius: $radius-pill;
    background: var(--brand-soft, #fdeee8);
    color: var(--brand-primary);
    font-size: 18rpx;
    line-height: 26rpx;
    text-align: center;
  }

  &__bar {
    width: 30rpx;
    height: 6rpx;
    border-radius: $radius-pill;
    margin-top: 10rpx;
    background: transparent;
    transition: background 0.2s ease;
  }

  &__item.is-active {
    .lb-segment__label {
      color: $color-ink;
      font-weight: 700;
      font-size: 30rpx;
    }

    .lb-segment__bar {
      background: var(--brand-gradient, linear-gradient(135deg, #f89b70, #e8603c));
    }
  }
}
</style>
