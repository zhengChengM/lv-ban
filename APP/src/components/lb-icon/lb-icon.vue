<template>
  <image class="lb-icon" :src="src" :style="sizeStyle" mode="aspectFit" />
</template>

<script setup>
import { computed } from 'vue'
import { appStore } from '@/store/app'
import { skins, defaultSkin } from '@/styles/theme/tokens'

const props = defineProps({
  name: { type: String, default: 'chevron-right' },
  size: { type: [Number, String], default: 36 },
  color: { type: String, default: '#24201B' },
  stroke: { type: [Number, String], default: 1.8 }
})

const FILLED = ['heart-fill', 'star-fill', 'play', 'dot']

const PATHS = {
  'chevron-left': '<polyline points="15 4.5 7.5 12 15 19.5"/>',
  'chevron-right': '<polyline points="9 4.5 16.5 12 9 19.5"/>',
  'chevron-down': '<polyline points="4.5 9 12 16.5 19.5 9"/>',
  close: '<path d="M6 6l12 12M18 6L6 18"/>',
  plus: '<path d="M12 5v14M5 12h14"/>',
  minus: '<path d="M5 12h14"/>',
  search: '<circle cx="11" cy="11" r="6.8"/><path d="M16 16l5 5"/>',
  location:
    '<path d="M12 21s-7-6.1-7-11a7 7 0 1 1 14 0c0 4.9-7 11-7 11z"/><circle cx="12" cy="10" r="2.6"/>',
  compass:
    '<circle cx="12" cy="12" r="9"/><path d="M15.8 8.2l-2.6 5-5 2.6 2.6-5 5-2.6z"/>',
  heart:
    '<path d="M12 20.4l-1.4-1.3C6.2 15 3 12 3 8.4 3 5.8 5 3.8 7.6 3.8c1.5 0 2.9.7 3.8 1.8l.6.8.6-.8c.9-1.1 2.3-1.8 3.8-1.8C19 3.8 21 5.8 21 8.4c0 3.6-3.2 6.6-7.6 10.7L12 20.4z"/>',
  'heart-fill':
    '<path d="M12 20.4l-1.4-1.3C6.2 15 3 12 3 8.4 3 5.8 5 3.8 7.6 3.8c1.5 0 2.9.7 3.8 1.8l.6.8.6-.8c.9-1.1 2.3-1.8 3.8-1.8C19 3.8 21 5.8 21 8.4c0 3.6-3.2 6.6-7.6 10.7L12 20.4z"/>',
  star: '<path d="M12 3.5l2.7 5.6 6.1.9-4.4 4.3 1 6.1-5.4-2.9-5.4 2.9 1-6.1L3.2 10l6.1-.9L12 3.5z"/>',
  'star-fill':
    '<path d="M12 3.5l2.7 5.6 6.1.9-4.4 4.3 1 6.1-5.4-2.9-5.4 2.9 1-6.1L3.2 10l6.1-.9L12 3.5z"/>',
  comment:
    '<path d="M21 11.5c0 4.4-3.9 8-8.7 8H8.2L4 22v-5.1A7.6 7.6 0 0 1 3.6 11.5c0-4.4 3.9-8 8.7-8s8.7 3.6 8.7 8z"/>',
  share:
    '<circle cx="18" cy="5" r="2.6"/><circle cx="6" cy="12" r="2.6"/><circle cx="18" cy="19" r="2.6"/><path d="M8.3 10.7l7.4-4.3M8.3 13.3l7.4 4.3"/>',
  camera:
    '<path d="M4 8.5h3l1.5-2.7h7L17 8.5h3a1.5 1.5 0 0 1 1.5 1.5v8A1.5 1.5 0 0 1 20 19.5H4A1.5 1.5 0 0 1 2.5 18v-8A1.5 1.5 0 0 1 4 8.5z"/><circle cx="12" cy="13.7" r="3.6"/>',
  trash: '<path d="M4 7h16M9.5 7V5h5v2M6 7l1 13h10l1-13M10 11v6M14 11v6"/>',
  wallet: '<rect x="3" y="6" width="18" height="13" rx="3"/><path d="M3 10h18M16.5 14.5h1.5"/>',
  bag: '<path d="M5.5 8h13l1.2 12.5H4.3L5.5 8z"/><path d="M9 8V6.5a3 3 0 0 1 6 0V8"/>',
  receipt:
    '<path d="M6 3.5h12v17l-3-2-3 2-3-2-3 2v-17z"/><path d="M9 8.5h6M9 12h6M9 15.5h4"/>',
  shield:
    '<path d="M12 3l7 2.8v6.1c0 4.4-3 7.5-7 9-4-1.5-7-4.6-7-9V5.8L12 3z"/><path d="M9 12l2 2 4-4"/>',
  phone:
    '<path d="M20.5 16.9v2.6a2 2 0 0 1-2.2 2c-3.7-.4-7.2-1.8-10.2-4a19.5 19.5 0 0 1-4.2-4.2C2.7 10.3 1.5 6.8 1.1 3.1a2 2 0 0 1 2-2.2h2.6a2 2 0 0 1 2 1.7c.1 1.2.4 2.3.8 3.4a2 2 0 0 1-.5 2.1L6.8 9.3a16 16 0 0 0 6.4 6.4l1.2-1.2a2 2 0 0 1 2.1-.5c1.1.4 2.2.7 3.4.8a2 2 0 0 1 1.6 2.1z"/>',
  navigation: '<path d="M20.5 3.5L3.8 10.2l6.8 2.8 2.8 6.8 7.1-16.3z"/>',
  alert: '<path d="M12 3.2L22 20.8H2L12 3.2z"/><path d="M12 9v5M12 17.4v.1"/>',
  edit: '<path d="M12 20.5h9M16.3 3.7a2.2 2.2 0 0 1 3.1 3.1L7.3 19l-4.2 1.1L4.2 16 16.3 3.7z"/>',
  check: '<polyline points="20 6 9 17 4 12"/>',
  'check-circle': '<circle cx="12" cy="12" r="9"/><polyline points="8.2 12.2 11.2 15.2 16.2 9.6"/>',
  clock: '<circle cx="12" cy="12" r="9"/><polyline points="12 7 12 12.4 16 14.4"/>',
  calendar:
    '<rect x="3.5" y="5" width="17" height="15.5" rx="2.5"/><path d="M3.5 10h17M8 3v4M16 3v4"/>',
  users:
    '<circle cx="9" cy="8.5" r="3.5"/><path d="M2.8 20c.3-3.4 3-5.4 6.2-5.4s5.9 2 6.2 5.4"/><path d="M16 5.4a3.4 3.4 0 0 1 0 6.4M18.2 19.8c0-2.2-.8-3.9-2.2-4.9"/>',
  message: '<rect x="2.8" y="4.5" width="18.4" height="13" rx="3"/><path d="M7 17.5V21l3.6-3.5"/>',
  user: '<circle cx="12" cy="8" r="4"/><path d="M4.5 21c.4-3.8 3.4-6.2 7.5-6.2s7.1 2.4 7.5 6.2"/>',
  lock: '<rect x="4.5" y="10" width="15" height="10.5" rx="2.5"/><path d="M8 10V7.5a4 4 0 0 1 8 0V10"/>',
  palette:
    '<path d="M12 3a9 9 0 1 0 0 18c1.5 0 2.2-.9 2.2-1.9 0-1.6-1.6-2-1.6-3.2 0-1 .8-1.8 2-1.8h2.1A4.3 4.3 0 0 0 21 9.8C21 6 17 3 12 3z"/><circle cx="7.4" cy="10.4" r="1"/><circle cx="10.4" cy="6.9" r="1"/><circle cx="15.2" cy="7.6" r="1"/>',
  sliders: '<path d="M4 7h9M17 7h3M4 17h3M11 17h9"/><circle cx="15" cy="7" r="2.2"/><circle cx="9" cy="17" r="2.2"/>',
  logout:
    '<path d="M9.5 20.5H5.5a2 2 0 0 1-2-2v-13a2 2 0 0 1 2-2h4"/><polyline points="16 16.5 20.5 12 16 7.5"/><path d="M20.5 12H9.5"/>',
  eye: '<path d="M2.5 12s3.5-6.5 9.5-6.5S21.5 12 21.5 12s-3.5 6.5-9.5 6.5S2.5 12 2.5 12z"/><circle cx="12" cy="12" r="3"/>',
  image:
    '<rect x="3" y="4" width="18" height="16" rx="2.5"/><circle cx="8.6" cy="9.4" r="1.6"/><path d="M3.5 17l5-5 4 4 3-3 5 5"/>',
  list: '<path d="M8 6h12M8 12h12M8 18h12M4 6h.1M4 12h.1M4 18h.1"/>',
  grid:
    '<rect x="3.5" y="3.5" width="7" height="7" rx="1.5"/><rect x="13.5" y="3.5" width="7" height="7" rx="1.5"/><rect x="3.5" y="13.5" width="7" height="7" rx="1.5"/><rect x="13.5" y="13.5" width="7" height="7" rx="1.5"/>',
  'arrow-up': '<path d="M12 20V4M5.5 10.5L12 4l6.5 6.5"/>',
  'arrow-right': '<path d="M4 12h15M13 6l6 6-6 6"/>',
  ticket:
    '<path d="M3 8.5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2v1.7a2 2 0 0 0 0 3.6v1.7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-1.7a2 2 0 0 0 0-3.6V8.5z"/><path d="M9 6.5v11" stroke-dasharray="2 2.6"/>',
  sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2.5v2M12 19.5v2M2.5 12h2M19.5 12h2M5.3 5.3l1.4 1.4M17.3 17.3l1.4 1.4M18.7 5.3l-1.4 1.4M6.7 17.3l-1.4 1.4"/>',
  play: '<path d="M8 5.5l11 6.5-11 6.5v-13z"/>'
}

const resolvedColor = computed(() => {
  const skin = skins[appStore.skin] || skins[defaultSkin]
  if (props.color === 'brand' || props.color === 'var(--brand-primary)') return skin.primary
  if (props.color === 'var(--brand-deep)') return skin.deep
  return props.color
})

const src = computed(() => {
  const body = PATHS[props.name] || ''
  const filled = FILLED.includes(props.name)
  const paint = filled
    ? `fill="${resolvedColor.value}" stroke="none"`
    : `fill="none" stroke="${resolvedColor.value}" stroke-width="${props.stroke}" stroke-linecap="round" stroke-linejoin="round"`
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" ${paint}>${body}</svg>`
  return `data:image/svg+xml,${encodeURIComponent(svg)}`
})

const sizeStyle = computed(() => ({
  width: typeof props.size === 'number' ? `${props.size}rpx` : props.size,
  height: typeof props.size === 'number' ? `${props.size}rpx` : props.size
}))
</script>

<style lang="scss" scoped>
.lb-icon {
  flex-shrink: 0;
}
</style>
