<template>
  <div class="ui-tabs">
    <button
      v-for="item in items"
      :key="item.key"
      class="ui-tabs__item"
      :class="{ 'is-active': modelValue === item.key }"
      @click="$emit('update:modelValue', item.key)"
    >
      {{ item.label }}
      <span v-if="item.count !== undefined" class="ui-tabs__count">{{ item.count }}</span>
    </button>
  </div>
</template>

<script setup>
defineProps({
  items: { type: Array, default: () => [] },
  modelValue: { type: [String, Number], default: '' }
})

defineEmits(['update:modelValue'])
</script>

<style scoped>
.ui-tabs {
  display: flex;
  align-items: center;
  gap: 24px;
  border-bottom: 1px solid var(--line);
  padding: 0 20px;
  overflow-x: auto;
}

.ui-tabs__item {
  position: relative;
  height: 48px;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  color: var(--muted);
  white-space: nowrap;
  transition: color 0.16s ease;
}

.ui-tabs__item:hover {
  color: var(--ink);
}

.ui-tabs__item.is-active {
  color: var(--ink);
  font-weight: 600;
}

.ui-tabs__item.is-active::after {
  content: '';
  position: absolute;
  left: 0;
  right: 0;
  bottom: -1px;
  height: 2px;
  border-radius: 2px 2px 0 0;
  background: var(--brand);
}

.ui-tabs__count {
  min-width: 18px;
  height: 17px;
  padding: 0 5px;
  border-radius: 999px;
  background: #f1ebe3;
  color: var(--muted);
  font-size: 10px;
  font-weight: 500;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.ui-tabs__item.is-active .ui-tabs__count {
  background: var(--brand-soft);
  color: var(--brand-deep);
}
</style>
