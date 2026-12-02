<template>
  <svg :width="width" :height="height" :viewBox="`0 0 ${width} ${height}`" class="spark" preserveAspectRatio="none">
    <defs>
      <linearGradient :id="gradId" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0%" :stop-color="color" stop-opacity="0.22" />
        <stop offset="100%" :stop-color="color" stop-opacity="0" />
      </linearGradient>
    </defs>
    <path v-if="area" :d="areaPath" :fill="`url(#${gradId})`" />
    <path :d="linePath" fill="none" :stroke="color" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" />
  </svg>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  values: { type: Array, default: () => [] },
  color: { type: String, default: '#e8603c' },
  width: { type: Number, default: 96 },
  height: { type: Number, default: 30 },
  area: { type: Boolean, default: true }
})

const gradId = `spark-${Math.random().toString(36).slice(2, 9)}`

const bounds = computed(() => {
  const values = props.values.length ? props.values : [0, 0]
  const min = Math.min(...values)
  const max = Math.max(...values)
  return { min, span: max - min || 1 }
})

const points = computed(() => {
  const values = props.values.length ? props.values : [0, 0]
  const { min, span } = bounds.value
  return values.map((value, index) => ({
    x: (props.width * index) / Math.max(1, values.length - 1),
    y: 3 + (props.height - 6) * (1 - (value - min) / span)
  }))
})

const linePath = computed(() => {
  const list = points.value
  if (list.length < 2) return ''
  let d = `M${list[0].x},${list[0].y}`
  for (let i = 0; i < list.length - 1; i += 1) {
    const p0 = list[i - 1] || list[i]
    const p1 = list[i]
    const p2 = list[i + 1]
    const p3 = list[i + 2] || p2
    const c1x = p1.x + (p2.x - p0.x) / 6
    const c1y = p1.y + (p2.y - p0.y) / 6
    const c2x = p2.x - (p3.x - p1.x) / 6
    const c2y = p2.y - (p3.y - p1.y) / 6
    d += ` C${c1x},${c1y} ${c2x},${c2y} ${p2.x},${p2.y}`
  }
  return d
})

const areaPath = computed(() => {
  const list = points.value
  if (list.length < 2) return ''
  return `${linePath.value} L${props.width},${props.height} L0,${props.height} Z`
})
</script>

<style scoped>
.spark {
  display: block;
  overflow: visible;
}
</style>
