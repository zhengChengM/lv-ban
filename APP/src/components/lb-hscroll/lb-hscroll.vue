<template>
  <scroll-view ref="scrollRef" class="lb-hscroll" scroll-x :show-scrollbar="false">
    <view class="lb-hscroll__row" :style="{ gap, padding }">
      <slot />
    </view>
  </scroll-view>
</template>

<script setup>
import { onBeforeUnmount, onMounted, ref } from 'vue'

defineProps({
  gap: { type: String, default: '20rpx' },
  padding: { type: String, default: '4rpx 32rpx 24rpx' }
})

const scrollRef = ref(null)
let hostEl = null
let mainEl = null

/** 仅 H5 需要：桌面浏览器用鼠标拖拽模拟横向滑动，移动端走原生触摸滚动 */
function resolveScrollEl() {
  if (typeof window === 'undefined') return
  const instance = scrollRef.value
  if (!instance) return
  hostEl = instance.$el || instance
  mainEl = typeof instance.$getMain === 'function' ? instance.$getMain() : null
  if (!mainEl && hostEl && hostEl.querySelector) {
    const content = hostEl.querySelector('.uni-scroll-view-content')
    mainEl = content ? content.parentElement : null
  }
  if (hostEl && hostEl.addEventListener) hostEl.addEventListener('mousedown', onMouseDown)
}

function onMouseDown(event) {
  if (!mainEl || event.button !== 0) return
  const startX = event.clientX
  const startLeft = mainEl.scrollLeft
  let moved = false

  const onMove = (moveEvent) => {
    const delta = moveEvent.clientX - startX
    if (Math.abs(delta) > 4) moved = true
    if (!moved) return
    moveEvent.preventDefault()
    mainEl.scrollLeft = startLeft - delta
  }

  const onUp = () => {
    window.removeEventListener('mousemove', onMove)
    window.removeEventListener('mouseup', onUp)
    document.body.style.userSelect = ''
    if (moved && hostEl) {
      const suppress = (clickEvent) => {
        clickEvent.stopPropagation()
        clickEvent.preventDefault()
      }
      hostEl.addEventListener('click', suppress, true)
      setTimeout(() => hostEl.removeEventListener('click', suppress, true), 0)
    }
  }

  document.body.style.userSelect = 'none'
  window.addEventListener('mousemove', onMove)
  window.addEventListener('mouseup', onUp)
}

onMounted(resolveScrollEl)

onBeforeUnmount(() => {
  if (hostEl) hostEl.removeEventListener('mousedown', onMouseDown)
})
</script>

<style lang="scss" scoped>
.lb-hscroll {
  display: block;

  &__row {
    display: inline-flex;
    align-items: stretch;
    vertical-align: top;
    white-space: nowrap;
  }
}
</style>
