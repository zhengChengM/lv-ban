<template>
  <view class="lb-load-more">
    <view v-if="status === 'loading'" class="lb-load-more__loading">
      <view class="lb-load-more__spinner" />
      <text>正在加载</text>
    </view>
    <text v-else-if="status === 'nomore'">— 已经到底啦 —</text>
    <text v-else-if="status === 'more'">上拉加载更多</text>
  </view>
</template>

<script setup>
defineProps({
  status: { type: String, default: 'more' }
})
</script>

<style lang="scss" scoped>
.lb-load-more {
  padding: 30rpx 0 40rpx;
  text-align: center;
  font-size: 22rpx;
  color: $color-faint;

  &__loading {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 12rpx;
  }

  &__spinner {
    width: 24rpx;
    height: 24rpx;
    border: 3rpx solid $color-line-strong;
    border-top-color: var(--brand-primary);
    border-radius: 50%;
    animation: lb-loading 0.7s linear infinite;
  }
}

@keyframes lb-loading {
  to {
    transform: rotate(360deg);
  }
}
</style>
