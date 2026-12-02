<template>
  <div class="ui-empty">
    <div class="ui-empty__art">
      <UiIcon :name="icon" :size="26" color="#c8bfb2" />
    </div>
    <p class="ui-empty__title">{{ title }}</p>
    <p v-if="desc" class="ui-empty__desc">{{ desc }}</p>
    <div v-if="$slots.default" class="ui-empty__action">
      <slot />
    </div>
  </div>
</template>

<script setup>
import UiIcon from './UiIcon.vue'

defineProps({
  icon: { type: String, default: 'list' },
  title: { type: String, default: '暂无数据' },
  desc: { type: String, default: '' }
})
</script>

<style scoped>
.ui-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 52px 20px;
  text-align: center;
}

.ui-empty__art {
  width: 54px;
  height: 54px;
  border-radius: 18px;
  background: var(--surface-alt);
  border: 1px dashed var(--line-strong);
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 14px;
}

.ui-empty__title {
  font-size: 13px;
  font-weight: 500;
  color: var(--ink-2);
}

.ui-empty__desc {
  margin-top: 4px;
  font-size: 12px;
  color: var(--faint);
}

.ui-empty__action {
  margin-top: 14px;
}
</style>
