<template>
  <button
    class="ui-btn"
    :class="[`ui-btn--${variant}`, `ui-btn--${size}`, { 'is-block': block, 'is-loading': loading }]"
    :disabled="disabled || loading"
    type="button"
  >
    <span v-if="loading" class="ui-btn__spinner" />
    <slot name="icon" />
    <span v-if="$slots.default" class="ui-btn__text"><slot /></span>
  </button>
</template>

<script setup>
defineProps({
  variant: { type: String, default: 'secondary' },
  size: { type: String, default: 'md' },
  block: Boolean,
  loading: Boolean,
  disabled: Boolean
})
</script>

<style scoped>
.ui-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  height: 37px;
  padding: 0 15px;
  border-radius: 10px;
  border: 1px solid transparent;
  font-size: 13px;
  font-weight: 500;
  letter-spacing: 0.01em;
  white-space: nowrap;
  transition: background-color 0.18s ease, border-color 0.18s ease, color 0.18s ease, box-shadow 0.18s ease,
    transform 0.12s ease;
}

.ui-btn:active:not(:disabled) {
  transform: translateY(1px);
}

.ui-btn:disabled {
  cursor: not-allowed;
  opacity: 0.5;
}

.ui-btn--sm {
  height: 31px;
  padding: 0 11px;
  font-size: 12px;
  border-radius: 8px;
}

.ui-btn--lg {
  height: 44px;
  padding: 0 20px;
  font-size: 14px;
  border-radius: 12px;
}

.is-block {
  width: 100%;
}

/* 主按钮 */
.ui-btn--primary {
  color: #fff;
  background: var(--brand);
  border-color: var(--brand);
  box-shadow: 0 8px 18px -10px rgba(232, 96, 60, 0.9);
}

.ui-btn--primary:hover:not(:disabled) {
  background: var(--brand-deep);
  border-color: var(--brand-deep);
}

/* 次要按钮（默认） */
.ui-btn--secondary {
  color: var(--ink-2);
  background: #fff;
  border-color: var(--line-strong);
}

.ui-btn--secondary:hover:not(:disabled) {
  border-color: #d3c7b7;
  background: var(--surface-alt);
  color: var(--ink);
}

/* 柔和品牌 */
.ui-btn--soft {
  color: var(--brand-deep);
  background: var(--brand-soft);
  border-color: transparent;
}

.ui-btn--soft:hover:not(:disabled) {
  background: var(--brand-tint);
}

/* 幽灵 */
.ui-btn--ghost {
  color: var(--muted);
  background: transparent;
}

.ui-btn--ghost:hover:not(:disabled) {
  color: var(--ink);
  background: rgba(36, 32, 27, 0.045);
}

/* 危险 */
.ui-btn--danger {
  color: var(--danger);
  background: #fff;
  border-color: #f0cfcb;
}

.ui-btn--danger:hover:not(:disabled) {
  background: var(--danger-soft);
  border-color: #e8b7b2;
}

.ui-btn--danger-solid {
  color: #fff;
  background: var(--danger);
  border-color: var(--danger);
}

.ui-btn--danger-solid:hover:not(:disabled) {
  background: #c23b33;
}

.ui-btn__text {
  display: inline-flex;
  align-items: center;
}

.ui-btn__spinner {
  width: 13px;
  height: 13px;
  border: 1.6px solid currentColor;
  border-top-color: transparent;
  border-radius: 50%;
  animation: spin 0.7s linear infinite;
}
</style>
