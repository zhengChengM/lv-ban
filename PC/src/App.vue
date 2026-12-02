<template>
  <router-view />

  <Teleport to="body">
    <Transition name="toast">
      <div v-if="uiState.toast.visible" class="toast" :class="`toast--${uiState.toast.tone}`">
        <UiIcon :name="toastIcon" :size="16" />
        <span>{{ uiState.toast.message }}</span>
      </div>
    </Transition>

    <UiModal
      v-model="uiState.confirm.visible"
      :title="uiState.confirm.title"
      :width="420"
      @close="resolveConfirm(false)"
    >
      <p class="confirm-text">{{ uiState.confirm.content }}</p>
      <template #footer>
        <UiButton variant="secondary" @click="resolveConfirm(false)">{{ uiState.confirm.cancelText }}</UiButton>
        <UiButton :variant="uiState.confirm.tone === 'danger' ? 'danger-solid' : 'primary'" @click="resolveConfirm(true)">
          {{ uiState.confirm.confirmText }}
        </UiButton>
      </template>
    </UiModal>
  </Teleport>
</template>

<script setup>
import { computed } from 'vue'
import { uiState, resolveConfirm } from '@/store/ui'
import UiModal from '@/components/ui/UiModal.vue'
import UiButton from '@/components/ui/UiButton.vue'
import UiIcon from '@/components/ui/UiIcon.vue'

const toastIcon = computed(() => {
  if (uiState.toast.tone === 'error') return 'x-circle'
  if (uiState.toast.tone === 'info') return 'info'
  return 'check-circle'
})
</script>

<style scoped>
.toast {
  position: fixed;
  top: 24px;
  left: 50%;
  transform: translateX(-50%);
  z-index: 1200;
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 11px 18px;
  border-radius: 12px;
  background: rgba(35, 29, 23, 0.94);
  color: #fff;
  font-size: 13px;
  box-shadow: var(--shadow-pop);
  backdrop-filter: blur(8px);
}

.toast--success {
  color: #eaf6f0;
}

.toast--error {
  color: #fdecea;
}

.toast--info {
  color: #f3f0e9;
}

.confirm-text {
  font-size: 13px;
  color: var(--ink-2);
  line-height: 1.75;
}

.toast-enter-active,
.toast-leave-active {
  transition: opacity 0.2s ease, transform 0.2s ease;
}

.toast-enter-from,
.toast-leave-to {
  opacity: 0;
  transform: translate(-50%, -8px);
}
</style>
