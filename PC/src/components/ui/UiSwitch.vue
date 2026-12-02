<template>
  <button
    class="ui-switch"
    type="button"
    role="switch"
    :aria-checked="modelValue"
    :class="{ 'is-on': modelValue, 'is-sm': size === 'sm' }"
    :disabled="disabled"
    @click="$emit('update:modelValue', !modelValue)"
  >
    <span class="ui-switch__thumb" />
  </button>
</template>

<script setup>
defineProps({
  modelValue: Boolean,
  disabled: Boolean,
  size: { type: String, default: 'md' }
})

defineEmits(['update:modelValue'])
</script>

<style scoped>
.ui-switch {
  width: 38px;
  height: 22px;
  border-radius: 999px;
  background: #e3dad0;
  padding: 2px;
  display: inline-flex;
  align-items: center;
  transition: background-color 0.2s ease;
  flex-shrink: 0;
}

.ui-switch__thumb {
  width: 18px;
  height: 18px;
  border-radius: 50%;
  background: #fff;
  box-shadow: 0 1px 3px rgba(50, 35, 20, 0.25);
  transition: transform 0.2s cubic-bezier(0.3, 1.4, 0.5, 1);
}

.ui-switch.is-on {
  background: var(--brand);
}

.ui-switch.is-on .ui-switch__thumb {
  transform: translateX(16px);
}

.ui-switch.is-sm {
  width: 32px;
  height: 19px;
}

.ui-switch.is-sm .ui-switch__thumb {
  width: 15px;
  height: 15px;
}

.ui-switch.is-sm.is-on .ui-switch__thumb {
  transform: translateX(13px);
}

.ui-switch:disabled {
  opacity: 0.45;
  cursor: not-allowed;
}
</style>
