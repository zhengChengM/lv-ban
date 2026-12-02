<template>
  <view v-if="visible" class="lb-sheet">
    <view class="lb-sheet__mask" @tap="onMaskTap" @touchmove.stop.prevent />
    <view class="lb-sheet__panel">
      <view class="lb-sheet__handle" />
      <view v-if="title" class="lb-sheet__head">
        <text class="lb-sheet__title">{{ title }}</text>
        <view class="lb-sheet__close" @tap="close">
          <lb-icon name="close" :size="30" color="#8C847A" />
        </view>
      </view>
      <scroll-view scroll-y class="lb-sheet__body" :style="{ maxHeight: bodyMaxHeight }">
        <slot />
      </scroll-view>
      <view class="lb-sheet__safe" />
    </view>
  </view>
</template>

<script setup>
const props = defineProps({
  visible: { type: Boolean, default: false },
  title: { type: String, default: '' },
  maskClosable: { type: Boolean, default: true },
  bodyMaxHeight: { type: String, default: '64vh' }
})

const emit = defineEmits(['update:visible', 'close'])

function close() {
  emit('update:visible', false)
  emit('close')
}

function onMaskTap() {
  if (props.maskClosable) close()
}
</script>

<style lang="scss" scoped>
.lb-sheet {
  position: fixed;
  top: 0;
  right: 0;
  bottom: 0;
  left: 0;
  z-index: 900;
  display: flex;
  flex-direction: column;
  justify-content: flex-end;

  &__mask {
    position: absolute;
    top: 0;
    right: 0;
    bottom: 0;
    left: 0;
    background: rgba(28, 23, 18, 0.46);
    animation: lb-fade 0.24s ease;
  }

  &__panel {
    position: relative;
    background: $color-surface;
    border-radius: 40rpx 40rpx 0 0;
    padding: 16rpx 32rpx 0;
    animation: lb-up 0.28s cubic-bezier(0.22, 0.7, 0.28, 1);
    box-shadow: 0 -20rpx 60rpx rgba(40, 28, 18, 0.18);
  }

  &__handle {
    width: 68rpx;
    height: 8rpx;
    border-radius: $radius-pill;
    background: $color-line-strong;
    margin: 0 auto 18rpx;
  }

  &__head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding-bottom: 20rpx;
  }

  &__title {
    font-size: 34rpx;
    font-weight: 700;
    color: $color-ink;
  }

  &__close {
    width: 56rpx;
    height: 56rpx;
    border-radius: 50%;
    background: $color-surface-alt;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  &__body {
    padding-bottom: 24rpx;
  }

  &__safe {
    height: constant(safe-area-inset-bottom);
    height: env(safe-area-inset-bottom);
  }
}

@keyframes lb-up {
  from {
    transform: translateY(100%);
  }
  to {
    transform: translateY(0);
  }
}

@keyframes lb-fade {
  from {
    opacity: 0;
  }
  to {
    opacity: 1;
  }
}
</style>
