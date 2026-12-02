<template>
  <div class="donut" :style="{ width: `${size}px`, height: `${size}px` }">
    <svg :viewBox="`0 0 ${box} ${box}`">
      <circle :cx="center" :cy="center" :r="radius" fill="none" stroke="#f4efe8" :stroke-width="thickness" />
      <circle
        v-for="(item, index) in segments"
        :key="index"
        :cx="center"
        :cy="center"
        :r="radius"
        fill="none"
        :stroke="item.color"
        :stroke-width="thickness"
        :stroke-dasharray="`${item.length} ${circumference}`"
        :stroke-dashoffset="-item.offset"
        stroke-linecap="round"
        transform-origin="center"
        :transform="`rotate(-90 ${center} ${center})`"
        class="donut__seg"
      />
    </svg>
    <div class="donut__center">
      <p class="donut__value num">{{ centerValue }}</p>
      <p v-if="centerLabel" class="donut__label">{{ centerLabel }}</p>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  items: { type: Array, default: () => [] },
  size: { type: Number, default: 158 },
  thickness: { type: Number, default: 14 },
  centerValue: { type: [String, Number], default: '' },
  centerLabel: { type: String, default: '' }
})

const box = 140
const center = box / 2
const radius = computed(() => 54)
const circumference = computed(() => 2 * Math.PI * radius.value)

const segments = computed(() => {
  const total = props.items.reduce((sum, item) => sum + (Number(item.value) || 0), 0) || 1
  let offset = 0
  return props.items.map((item) => {
    const value = Number(item.value) || 0
    const full = (value / total) * circumference.value
    const length = Math.max(0, full - 3)
    const seg = { color: item.color, length, offset }
    offset += full
    return seg
  })
})
</script>

<style scoped>
.donut {
  position: relative;
  flex-shrink: 0;
}

.donut svg {
  width: 100%;
  height: 100%;
  display: block;
}

.donut__seg {
  transition: stroke-dasharray 0.5s ease;
}

.donut__center {
  position: absolute;
  inset: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 1px;
  pointer-events: none;
}

.donut__value {
  font-size: 24px;
  font-weight: 600;
  letter-spacing: -0.02em;
  color: var(--ink);
}

.donut__label {
  font-size: 11px;
  color: var(--muted);
}
</style>
