<template>
  <view class="lb-avatar" :class="{ 'lb-avatar--ring': ring }" :style="wrapStyle">
    <image v-if="src" class="lb-avatar__img" :src="src" mode="aspectFill" />
    <text v-else class="lb-avatar__text" :style="{ fontSize: textSize }">{{ initial }}</text>
  </view>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  src: { type: String, default: '' },
  size: { type: Number, default: 80 },
  name: { type: String, default: '' },
  ring: { type: Boolean, default: false },
  radius: { type: String, default: '50%' }
})

const wrapStyle = computed(() => ({
  width: `${props.size}rpx`,
  height: `${props.size}rpx`,
  borderRadius: props.radius
}))

const textSize = computed(() => `${Math.round(props.size * 0.4)}rpx`)
const initial = computed(() => (props.name || '旅').slice(0, 1))
</script>

<style lang="scss" scoped>
.lb-avatar {
  position: relative;
  overflow: hidden;
  flex-shrink: 0;
  background: var(--brand-soft, #fdeee8);

  &__img {
    width: 100%;
    height: 100%;
  }

  &__text {
    position: absolute;
    top: 0;
    right: 0;
    bottom: 0;
    left: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    color: var(--brand-primary);
    font-weight: 600;
  }

  &--ring {
    box-shadow: 0 0 0 5rpx rgba(255, 255, 255, 0.9), 0 0 0 7rpx rgba(255, 255, 255, 0.35);
  }
}
</style>
