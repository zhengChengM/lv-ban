<template>
  <div class="ui-table-wrap">
    <table class="ui-table" :class="{ 'is-clickable': clickable }">
      <colgroup>
        <col v-if="selectable" style="width: 46px" />
        <col
          v-for="col in columns"
          :key="col.key"
          :style="col.width ? { width: typeof col.width === 'number' ? `${col.width}px` : col.width } : null"
        />
      </colgroup>
      <thead>
        <tr>
          <th v-if="selectable" class="ui-table__check">
            <label class="check">
              <input type="checkbox" :checked="allChecked" :indeterminate.prop="someChecked" @change="toggleAll" />
              <span class="check__box" />
            </label>
          </th>
          <th
            v-for="col in columns"
            :key="col.key"
            :style="{ textAlign: col.align || 'left' }"
            :class="col.headerClass"
          >
            {{ col.title }}
          </th>
        </tr>
      </thead>
      <tbody v-if="loading">
        <tr v-for="n in skeletonRows" :key="`sk-${n}`" class="is-skeleton">
          <td v-if="selectable"><span class="sk sk--dot" /></td>
          <td v-for="col in columns" :key="col.key">
            <span class="sk" :style="{ width: `${40 + ((n * 13 + col.key.length * 7) % 45)}%` }" />
          </td>
        </tr>
      </tbody>
      <tbody v-else-if="rows.length">
        <tr
          v-for="(row, index) in rows"
          :key="row[rowKey] ?? index"
          :class="{ 'is-selected': isSelected(row) }"
          @click="onRowClick(row, index)"
        >
          <td v-if="selectable" class="ui-table__check" @click.stop>
            <label class="check">
              <input type="checkbox" :checked="isSelected(row)" @change="toggleRow(row)" />
              <span class="check__box" />
            </label>
          </td>
          <td
            v-for="col in columns"
            :key="col.key"
            :style="{ textAlign: col.align || 'left' }"
            :class="col.className"
          >
            <slot :name="`cell-${col.key}`" :row="row" :value="row[col.key]" :index="index">
              {{ row[col.key] }}
            </slot>
          </td>
        </tr>
      </tbody>
    </table>
    <UiEmpty v-if="!loading && !rows.length" :icon="emptyIcon" :title="emptyTitle" :desc="emptyDesc" />
  </div>
</template>

<script setup>
import { computed } from 'vue'
import UiEmpty from './UiEmpty.vue'

const props = defineProps({
  columns: { type: Array, required: true },
  rows: { type: Array, default: () => [] },
  rowKey: { type: String, default: 'id' },
  selectable: Boolean,
  selected: { type: Array, default: () => [] },
  loading: Boolean,
  clickable: Boolean,
  skeletonRows: { type: Number, default: 6 },
  emptyIcon: { type: String, default: 'list' },
  emptyTitle: { type: String, default: '暂无数据' },
  emptyDesc: { type: String, default: '调整筛选条件后再试试' }
})

const emit = defineEmits(['row-click', 'update:selected'])

const allChecked = computed(() => props.rows.length > 0 && props.rows.every((row) => isSelected(row)))
const someChecked = computed(
  () => props.rows.some((row) => isSelected(row)) && !allChecked.value
)

function isSelected(row) {
  return props.selected.includes(row[props.rowKey])
}

function toggleRow(row) {
  const key = row[props.rowKey]
  const next = isSelected(row) ? props.selected.filter((id) => id !== key) : [...props.selected, key]
  emit('update:selected', next)
}

function toggleAll() {
  emit('update:selected', allChecked.value ? [] : props.rows.map((row) => row[props.rowKey]))
}

function onRowClick(row, index) {
  if (props.clickable) emit('row-click', row, index)
}
</script>

<style scoped>
.ui-table-wrap {
  width: 100%;
  overflow-x: auto;
}

.ui-table {
  width: 100%;
  border-collapse: separate;
  border-spacing: 0;
  font-size: 13px;
}

.ui-table th {
  position: sticky;
  top: 0;
  z-index: 2;
  height: 42px;
  padding: 0 14px;
  background: var(--surface-alt);
  border-top: 1px solid var(--line);
  border-bottom: 1px solid var(--line);
  font-size: 11.5px;
  font-weight: 500;
  letter-spacing: 0.04em;
  color: var(--muted);
  white-space: nowrap;
}

.ui-table th:first-child {
  border-left: 1px solid var(--line);
  border-top-left-radius: 12px;
}

.ui-table th:last-child {
  border-right: 1px solid var(--line);
  border-top-right-radius: 12px;
}

.ui-table td {
  height: 62px;
  padding: 10px 14px;
  border-bottom: 1px solid var(--line-soft);
  color: var(--ink-2);
  vertical-align: middle;
}

.ui-table tbody tr {
  transition: background-color 0.15s ease;
}

.ui-table tbody tr:hover {
  background: #fdfaf6;
}

.ui-table tbody tr.is-selected {
  background: var(--brand-soft);
}

.ui-table.is-clickable tbody tr {
  cursor: pointer;
}

.ui-table__check {
  padding-left: 16px;
  padding-right: 0;
}

.check {
  display: inline-flex;
  position: relative;
  width: 16px;
  height: 16px;
  cursor: pointer;
}

.check input {
  position: absolute;
  opacity: 0;
  width: 100%;
  height: 100%;
  margin: 0;
  cursor: pointer;
}

.check__box {
  width: 16px;
  height: 16px;
  border-radius: 5px;
  border: 1.2px solid var(--line-strong);
  background: #fff;
  transition: all 0.15s ease;
}

.check input:checked + .check__box {
  background: var(--brand);
  border-color: var(--brand);
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='12' viewBox='0 0 24 24' fill='none' stroke='%23fff' stroke-width='3.2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M5 12.5l4.5 4.5L19 7'/%3E%3C/svg%3E");
  background-repeat: no-repeat;
  background-position: center;
}

.check input:indeterminate + .check__box {
  background: var(--brand);
  border-color: var(--brand);
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='12' viewBox='0 0 24 24' fill='none' stroke='%23fff' stroke-width='3.2' stroke-linecap='round'%3E%3Cpath d='M6 12h12'/%3E%3C/svg%3E");
  background-repeat: no-repeat;
  background-position: center;
}

.sk {
  display: block;
  height: 11px;
  border-radius: 999px;
  background: linear-gradient(90deg, #f1ebe3 25%, #f8f4ee 50%, #f1ebe3 75%);
  background-size: 200% 100%;
  animation: shimmer 1.3s infinite linear;
}

.sk--dot {
  width: 16px;
  height: 16px;
  border-radius: 5px;
}

@keyframes shimmer {
  from {
    background-position: 200% 0;
  }
  to {
    background-position: -200% 0;
  }
}
</style>
