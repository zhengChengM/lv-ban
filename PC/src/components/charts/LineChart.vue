<template>
  <div ref="wrap" class="line-chart" :style="{ height: `${height}px` }">
    <svg :width="width" :height="height" class="line-chart__svg" @mousemove="onMove" @mouseleave="active = -1">
      <defs>
        <linearGradient :id="gradId" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" :stop-color="color" stop-opacity="0.22" />
          <stop offset="100%" :stop-color="color" stop-opacity="0" />
        </linearGradient>
      </defs>
      <g>
        <line
          v-for="tick in ticks"
          :key="`grid-${tick.value}`"
          :x1="pad.left"
          :x2="width - pad.right"
          :y1="tick.y"
          :y2="tick.y"
          class="grid"
        />
        <text v-for="tick in ticks" :key="`ty-${tick.value}`" :x="pad.left - 10" :y="tick.y + 4" class="axis-y">
          {{ tick.label }}
        </text>
      </g>
      <path v-if="prevPath" :d="prevPath" class="line-prev" />
      <path v-if="areaPath" :d="areaPath" :fill="`url(#${gradId})`" />
      <path v-if="linePath" :d="linePath" fill="none" :stroke="color" stroke-width="2.2" stroke-linecap="round" />
      <g v-if="active > -1 && points[active]">
        <line
          :x1="points[active].x"
          :x2="points[active].x"
          :y1="pad.top"
          :y2="height - pad.bottom"
          class="cursor"
        />
        <circle :cx="points[active].x" :cy="points[active].y" r="5.5" fill="#fff" :stroke="color" stroke-width="2.4" />
      </g>
      <g>
        <text
          v-for="(label, index) in xLabels"
          :key="`x-${index}`"
          :x="points[index] ? points[index].x : 0"
          :y="height - 6"
          class="axis-x"
          :text-anchor="index === 0 ? 'start' : index === xLabels.length - 1 ? 'end' : 'middle'"
        >
          {{ label }}
        </text>
      </g>
    </svg>
    <div
      v-if="active > -1"
      class="line-tooltip"
      :style="{ left: `${tooltipLeft}px`, top: `${tooltipTop}px` }"
    >
      <p class="line-tooltip__label">{{ labels[active] }}</p>
      <p class="line-tooltip__value">
        <span class="dot" :style="{ background: color }" />{{ formatValue(values[active]) }}
      </p>
      <p v-if="prev[active] !== undefined" class="line-tooltip__prev">
        对比 {{ formatValue(prev[active]) }}
      </p>
    </div>
  </div>
</template>

<script setup>
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'

const props = defineProps({
  labels: { type: Array, default: () => [] },
  values: { type: Array, default: () => [] },
  prev: { type: Array, default: () => [] },
  color: { type: String, default: '#e8603c' },
  height: { type: Number, default: 250 },
  unit: { type: String, default: '' },
  formatter: { type: Function, default: null }
})

let seed = 0
const gradId = `line-grad-${(seed += 1)}-${Math.random().toString(36).slice(2, 7)}`

const wrap = ref(null)
const width = ref(720)
const active = ref(-1)
let observer = null

const pad = { left: 46, right: 14, top: 18, bottom: 28 }

onMounted(() => {
  if (!wrap.value) return
  const measure = () => {
    width.value = Math.max(280, wrap.value.clientWidth)
  }
  measure()
  observer = new ResizeObserver(measure)
  observer.observe(wrap.value)
})

onBeforeUnmount(() => observer && observer.disconnect())

const maxValue = computed(() => {
  const all = [...props.values, ...props.prev].filter((n) => Number.isFinite(n))
  const raw = Math.max(1, ...all)
  const magnitude = Math.pow(10, Math.floor(Math.log10(raw)))
  const normalized = raw / magnitude
  const nice = normalized <= 1 ? 1 : normalized <= 2 ? 2 : normalized <= 2.5 ? 2.5 : normalized <= 5 ? 5 : 10
  return nice * magnitude
})

const ticks = computed(() => {
  return Array.from({ length: 5 }, (_, i) => {
    const value = (maxValue.value / 4) * i
    return {
      value,
      y: pad.top + ((props.height - pad.top - pad.bottom) * (4 - i)) / 4,
      label: formatValue(value, true)
    }
  })
})

const plotWidth = computed(() => width.value - pad.left - pad.right)
const plotHeight = computed(() => props.height - pad.top - pad.bottom)

const points = computed(() => {
  const len = props.values.length
  if (!len) return []
  return props.values.map((value, index) => ({
    x: pad.left + (plotWidth.value * index) / Math.max(1, len - 1),
    y: pad.top + plotHeight.value * (1 - value / maxValue.value)
  }))
})

const prevPoints = computed(() => {
  const len = props.prev.length
  if (!len) return []
  return props.prev.map((value, index) => ({
    x: pad.left + (plotWidth.value * index) / Math.max(1, len - 1),
    y: pad.top + plotHeight.value * (1 - value / maxValue.value)
  }))
})

function smooth(list) {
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
}

const linePath = computed(() => smooth(points.value))
const prevPath = computed(() => smooth(prevPoints.value))
const areaPath = computed(() => {
  if (points.value.length < 2) return ''
  const bottom = props.height - pad.bottom
  return `${linePath.value} L${points.value[points.value.length - 1].x},${bottom} L${points.value[0].x},${bottom} Z`
})

const xLabels = computed(() => {
  const labels = props.labels
  if (!labels.length) return []
  const maxLabels = Math.max(2, Math.min(7, Math.floor(width.value / 92)))
  if (labels.length <= maxLabels) return labels
  const step = Math.ceil(labels.length / maxLabels)
  return labels.map((label, index) => {
    if (index === labels.length - 1) return label
    return index % step === 0 ? label : ''
  })
})

function formatValue(value, axis = false) {
  if (props.formatter) return props.formatter(value, axis)
  if (!Number.isFinite(value)) return '-'
  if (axis) {
    if (value >= 10000) return `${(value / 10000).toFixed(value >= 100000 ? 0 : 1)}万`
    return String(Math.round(value))
  }
  const rounded = Math.round(value * 100) / 100
  return `${rounded.toLocaleString('zh-CN')}${props.unit}`
}

function onMove(event) {
  const rect = event.currentTarget.getBoundingClientRect()
  const x = event.clientX - rect.left
  const ratio = (x - pad.left) / plotWidth.value
  const index = Math.round(ratio * (props.values.length - 1))
  active.value = Math.min(props.values.length - 1, Math.max(0, index))
}

const tooltipLeft = computed(() => {
  if (active.value < 0 || !points.value[active.value]) return 0
  return Math.min(Math.max(points.value[active.value].x - 60, 8), width.value - 148)
})

const tooltipTop = computed(() => {
  if (active.value < 0 || !points.value[active.value]) return 0
  return Math.max(4, points.value[active.value].y - 86)
})
</script>

<style scoped>
.line-chart {
  position: relative;
  width: 100%;
}

.line-chart__svg {
  display: block;
  overflow: visible;
}

.grid {
  stroke: var(--line-soft);
  stroke-width: 1;
  stroke-dasharray: 3 4;
}

.axis-y,
.axis-x {
  font-size: 10.5px;
  fill: var(--faint);
  letter-spacing: 0.02em;
}

.line-prev {
  fill: none;
  stroke: #d8cec1;
  stroke-width: 1.4;
  stroke-dasharray: 4 4;
}

.cursor {
  stroke: var(--line-strong);
  stroke-width: 1;
  stroke-dasharray: 3 3;
}

.line-tooltip {
  position: absolute;
  min-width: 128px;
  padding: 9px 12px;
  border-radius: 10px;
  background: rgba(35, 29, 23, 0.93);
  color: #fff;
  box-shadow: var(--shadow-float);
  pointer-events: none;
  animation: fade-in 0.14s ease both;
}

.line-tooltip__label {
  font-size: 10.5px;
  color: rgba(255, 255, 255, 0.6);
  letter-spacing: 0.04em;
}

.line-tooltip__value {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-top: 3px;
  font-size: 14px;
  font-weight: 600;
  font-variant-numeric: tabular-nums;
}

.line-tooltip__prev {
  margin-top: 2px;
  font-size: 10.5px;
  color: rgba(255, 255, 255, 0.55);
}

.dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
}
</style>
