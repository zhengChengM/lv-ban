<template>
  <view class="lb-stars" :class="{ 'lb-stars--editable': editable }">
    <view
      v-for="i in 5"
      :key="i"
      class="lb-stars__item"
      :style="{ padding: gap + 'rpx' }"
      @tap="onTap(i)"
    >
      <lb-icon
        :name="i <= activeValue ? 'star-fill' : 'star'"
        :size="size"
        :color="i <= activeValue ? '#DFA54C' : '#DCD4C9'"
      />
    </view>
  </view>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  value: { type: Number, default: 5 },
  size: { type: Number, default: 28 },
  gap: { type: Number, default: 2 },
  editable: { type: Boolean, default: false }
})

const emit = defineEmits(['update:value', 'change'])

const activeValue = computed(() => Math.round(props.value))

function onTap(index) {
  if (!props.editable) return
  emit('update:value', index)
  emit('change', index)
}
</script>

<style lang="scss" scoped>
.lb-stars {
  display: flex;
  align-items: center;
  margin-left: -2rpx;

  &__item {
    display: flex;
    align-items: center;
    justify-content: center;
    transition: transform 0.12s ease;
  }

  &--editable &__item:active {
    transform: scale(1.15);
  }
}
</style>
