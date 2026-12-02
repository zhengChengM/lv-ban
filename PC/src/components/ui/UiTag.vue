<template>
  <span class="ui-tag" :class="[`ui-tag--${tone}`, `ui-tag--${size}`, { 'is-plain': plain }]">
    <span v-if="dot" class="ui-tag__dot" />
    <slot />
  </span>
</template>

<script setup>
defineProps({
  tone: { type: String, default: 'gray' },
  size: { type: String, default: 'md' },
  dot: Boolean,
  plain: Boolean
})
</script>

<style scoped>
.ui-tag {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  height: 23px;
  padding: 0 9px;
  border-radius: 999px;
  font-size: 11.5px;
  font-weight: 500;
  line-height: 1;
  white-space: nowrap;
  border: 1px solid transparent;
}

.ui-tag--sm {
  height: 20px;
  padding: 0 7px;
  font-size: 11px;
}

.ui-tag--dot {
  padding-left: 7px;
}

.ui-tag__dot {
  width: 5px;
  height: 5px;
  border-radius: 50%;
  background: currentColor;
}

.ui-tag--coral {
  color: var(--brand-deep);
  background: var(--brand-soft);
}

.ui-tag--green {
  color: #237a52;
  background: var(--success-soft);
}

.ui-tag--amber {
  color: #9c6d0f;
  background: var(--warning-soft);
}

.ui-tag--red {
  color: #a8342d;
  background: var(--danger-soft);
}

.ui-tag--blue {
  color: #2b6470;
  background: var(--info-soft);
}

.ui-tag--gray {
  color: var(--muted);
  background: #f3eee7;
}

.ui-tag--ink {
  color: var(--ink);
  background: #efe9e0;
}

.ui-tag.is-plain {
  background: transparent;
  border-color: var(--line-strong);
  color: var(--muted);
}
</style>
