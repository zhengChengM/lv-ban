<template>
  <div class="ui-pagination">
    <span class="ui-pagination__total">共 <b class="num">{{ total }}</b> 条</span>
    <div class="ui-pagination__size">
      <select :value="pageSize" class="size-select" @change="onSize">
        <option v-for="size in pageSizes" :key="size" :value="size">{{ size }} 条/页</option>
      </select>
      <UiIcon name="chevron-down" :size="13" color="#b7afa4" class="size-chevron" />
    </div>
    <div class="ui-pagination__pages">
      <button class="pg-btn" :disabled="page <= 1" @click="go(page - 1)">
        <UiIcon name="chevron-left" :size="14" />
      </button>
      <button
        v-for="item in pageItems"
        :key="item.key"
        class="pg-btn"
        :class="{ 'is-active': item.value === page, 'is-dots': item.dots }"
        :disabled="item.dots"
        @click="!item.dots && go(item.value)"
      >
        {{ item.dots ? '···' : item.value }}
      </button>
      <button class="pg-btn" :disabled="page >= pageCount" @click="go(page + 1)">
        <UiIcon name="chevron-right" :size="14" />
      </button>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import UiIcon from './UiIcon.vue'

const props = defineProps({
  total: { type: Number, default: 0 },
  page: { type: Number, default: 1 },
  pageSize: { type: Number, default: 10 },
  pageSizes: { type: Array, default: () => [10, 20, 50] }
})

const emit = defineEmits(['update:page', 'update:pageSize'])

const pageCount = computed(() => Math.max(1, Math.ceil(props.total / props.pageSize)))

const pageItems = computed(() => {
  const count = pageCount.value
  const current = props.page
  if (count <= 7) {
    return Array.from({ length: count }, (_, i) => ({ key: i + 1, value: i + 1 }))
  }
  const items = [{ key: 1, value: 1 }]
  if (current > 3) items.push({ key: 'l', dots: true })
  const start = Math.max(2, current - 1)
  const end = Math.min(count - 1, current + 1)
  for (let i = start; i <= end; i += 1) items.push({ key: i, value: i })
  if (current < count - 2) items.push({ key: 'r', dots: true })
  items.push({ key: count, value: count })
  return items
})

function go(target) {
  const next = Math.min(Math.max(1, target), pageCount.value)
  if (next !== props.page) emit('update:page', next)
}

function onSize(event) {
  emit('update:pageSize', Number(event.target.value))
  emit('update:page', 1)
}
</script>

<style scoped>
.ui-pagination {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 14px 4px 2px;
  font-size: 12px;
  color: var(--muted);
}

.ui-pagination__total {
  margin-right: auto;
}

.ui-pagination__total b {
  color: var(--ink-2);
  font-weight: 600;
}

.ui-pagination__size {
  position: relative;
  display: flex;
  align-items: center;
}

.size-select {
  appearance: none;
  height: 30px;
  padding: 0 26px 0 10px;
  border: 1px solid var(--line-strong);
  border-radius: 8px;
  background: #fff;
  color: var(--ink-2);
  font-size: 12px;
  cursor: pointer;
  outline: none;
}

.size-select:focus {
  border-color: var(--brand);
}

.size-chevron {
  position: absolute;
  right: 8px;
  pointer-events: none;
}

.ui-pagination__pages {
  display: flex;
  align-items: center;
  gap: 4px;
}

.pg-btn {
  min-width: 30px;
  height: 30px;
  padding: 0 6px;
  border-radius: 8px;
  border: 1px solid transparent;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  color: var(--ink-2);
  font-variant-numeric: tabular-nums;
  transition: all 0.16s ease;
}

.pg-btn:hover:not(:disabled):not(.is-dots) {
  background: var(--surface-alt);
  border-color: var(--line);
}

.pg-btn.is-active {
  background: var(--brand);
  border-color: var(--brand);
  color: #fff;
  font-weight: 600;
}

.pg-btn:disabled {
  color: var(--faint);
  cursor: default;
}

.pg-btn.is-dots {
  cursor: default;
  color: var(--faint);
}
</style>
