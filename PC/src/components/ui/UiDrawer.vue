<template>
  <Teleport to="body">
    <Transition name="drawer">
      <div v-if="modelValue" class="drawer-root" @keydown.esc="close">
        <div class="drawer-mask" @click="close" />
        <aside class="drawer" :style="{ width: typeof width === 'number' ? `${width}px` : width }" role="dialog">
          <header class="drawer__head">
            <div class="drawer__titles">
              <p v-if="eyebrow" class="eyebrow">{{ eyebrow }}</p>
              <h2 class="drawer__title">{{ title }}</h2>
              <p v-if="subtitle" class="drawer__subtitle">{{ subtitle }}</p>
            </div>
            <button class="drawer__close" type="button" aria-label="关闭" @click="close">
              <UiIcon name="close" :size="18" />
            </button>
          </header>
          <div class="drawer__body">
            <slot />
          </div>
          <footer v-if="$slots.footer" class="drawer__foot">
            <slot name="footer" />
          </footer>
        </aside>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
import { watch, onBeforeUnmount } from 'vue'
import UiIcon from './UiIcon.vue'

const props = defineProps({
  modelValue: Boolean,
  title: { type: String, default: '' },
  subtitle: { type: String, default: '' },
  eyebrow: { type: String, default: '' },
  width: { type: [Number, String], default: 540 }
})

const emit = defineEmits(['update:modelValue', 'close'])

function close() {
  emit('update:modelValue', false)
  emit('close')
}

function onKeydown(event) {
  if (event.key === 'Escape' && props.modelValue) close()
}

watch(
  () => props.modelValue,
  (open) => {
    document.body.style.overflow = open ? 'hidden' : ''
    if (open) window.addEventListener('keydown', onKeydown)
    else window.removeEventListener('keydown', onKeydown)
  }
)

onBeforeUnmount(() => {
  document.body.style.overflow = ''
  window.removeEventListener('keydown', onKeydown)
})
</script>

<style scoped>
.drawer-root {
  position: fixed;
  inset: 0;
  z-index: 900;
}

.drawer-mask {
  position: absolute;
  inset: 0;
  background: rgba(30, 24, 18, 0.34);
  backdrop-filter: blur(2px);
}

.drawer {
  position: absolute;
  top: 0;
  right: 0;
  bottom: 0;
  max-width: 94vw;
  display: flex;
  flex-direction: column;
  background: var(--surface);
  box-shadow: -30px 0 80px -40px rgba(40, 28, 16, 0.5);
  border-left: 1px solid var(--line);
}

.drawer__head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
  padding: 22px 26px 18px;
  border-bottom: 1px solid var(--line);
}

.drawer__title {
  font-size: 18px;
  font-weight: 600;
  letter-spacing: 0.01em;
  margin-top: 3px;
}

.drawer__subtitle {
  margin-top: 5px;
  font-size: 12px;
  color: var(--muted);
}

.drawer__close {
  width: 32px;
  height: 32px;
  border-radius: 9px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  color: var(--muted);
  flex-shrink: 0;
  transition: all 0.16s ease;
}

.drawer__close:hover {
  background: var(--surface-alt);
  color: var(--ink);
}

.drawer__body {
  flex: 1;
  overflow-y: auto;
  padding: 22px 26px 30px;
}

.drawer__foot {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 10px;
  padding: 14px 26px;
  border-top: 1px solid var(--line);
  background: var(--surface-alt);
}

.drawer-enter-active,
.drawer-leave-active {
  transition: opacity 0.24s ease;
}

.drawer-enter-active .drawer,
.drawer-leave-active .drawer {
  transition: transform 0.28s cubic-bezier(0.22, 1, 0.36, 1);
}

.drawer-enter-from,
.drawer-leave-to {
  opacity: 0;
}

.drawer-enter-from .drawer,
.drawer-leave-to .drawer {
  transform: translateX(40px);
}
</style>
