<template>
  <span
    class="ui-avatar"
    :class="{ 'is-ring': ring }"
    :style="{ width: `${size}px`, height: `${size}px`, background: fallbackBg, fontSize: `${size * 0.36}px` }"
  >
    <img v-if="src && !broken" :src="src" :alt="name" @error="broken = true" />
    <span v-else>{{ initial }}</span>
  </span>
</template>

<script setup>
import { computed, ref } from 'vue'

const props = defineProps({
  src: { type: String, default: '' },
  name: { type: String, default: '' },
  size: { type: Number, default: 36 },
  ring: Boolean
})

const broken = ref(false)
const initial = computed(() => (props.name || '旅').slice(0, 1))
const fallbackBg = computed(() => {
  const palette = ['#f3d9cd', '#d9e9e4', '#e4dcf2', '#f6e6c8', '#f1d9d9']
  const code = (props.name || '旅').charCodeAt(0) || 0
  return palette[code % palette.length]
})
</script>

<style scoped>
.ui-avatar {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  overflow: hidden;
  color: #6b5a48;
  font-weight: 600;
  flex-shrink: 0;
  user-select: none;
  position: relative;
}

.ui-avatar img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.ui-avatar.is-ring {
  box-shadow: 0 0 0 2px #fff, 0 0 0 3.5px var(--brand-tint);
}
</style>
