import { reactive } from 'vue'

export const uiState = reactive({
  toast: { visible: false, message: '', tone: 'success' },
  confirm: {
    visible: false,
    title: '操作确认',
    content: '',
    confirmText: '确认',
    cancelText: '取消',
    tone: 'primary',
    resolve: null
  }
})

let toastTimer = null

export function toast(message, tone = 'success') {
  uiState.toast.message = message
  uiState.toast.tone = tone
  uiState.toast.visible = true
  clearTimeout(toastTimer)
  toastTimer = setTimeout(() => {
    uiState.toast.visible = false
  }, 2400)
}

export function confirmAction(options = {}) {
  return new Promise((resolve) => {
    uiState.confirm = {
      visible: true,
      title: options.title || '操作确认',
      content: options.content || '',
      confirmText: options.confirmText || '确认',
      cancelText: options.cancelText || '取消',
      tone: options.tone || 'primary',
      resolve
    }
  })
}

export function resolveConfirm(result) {
  uiState.confirm.visible = false
  if (uiState.confirm.resolve) uiState.confirm.resolve(result)
  uiState.confirm.resolve = null
}
