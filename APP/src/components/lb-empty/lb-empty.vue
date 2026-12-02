<template>
  <view class="lb-empty">
    <view class="lb-empty__icon">
      <lb-icon :name="icon" :size="56" color="#C9C1B6" />
    </view>
    <text class="lb-empty__title">{{ title }}</text>
    <text v-if="desc" class="lb-empty__desc">{{ desc }}</text>
    <lb-button v-if="action" variant="soft" size="sm" custom-style="margin-top: 28rpx" @tap="$emit('action')">
      {{ action }}
    </lb-button>
  </view>
</template>

<script setup>
defineProps({
  icon: { type: String, default: 'compass' },
  title: { type: String, default: '这里还很安静' },
  desc: { type: String, default: '' },
  action: { type: String, default: '' }
})

defineEmits(['action'])
</script>

<style lang="scss" scoped>
.lb-empty {
  padding: 100rpx 40rpx;
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;

  &__icon {
    width: 132rpx;
    height: 132rpx;
    border-radius: 50%;
    background: $color-surface-alt;
    display: flex;
    align-items: center;
    justify-content: center;
    margin-bottom: 28rpx;
  }

  &__title {
    font-size: 29rpx;
    color: $color-ink-2;
    font-weight: 600;
  }

  &__desc {
    margin-top: 10rpx;
    font-size: 24rpx;
    color: $color-faint;
    line-height: 1.7;
    max-width: 460rpx;
  }
}
</style>
