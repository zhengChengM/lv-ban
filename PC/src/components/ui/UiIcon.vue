<template>
  <svg
    :width="size"
    :height="size"
    viewBox="0 0 24 24"
    :fill="isFilled ? color : 'none'"
    :stroke="isFilled ? 'none' : color"
    :stroke-width="strokeWidth"
    stroke-linecap="round"
    stroke-linejoin="round"
    aria-hidden="true"
    v-html="markup"
  />
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  name: { type: String, required: true },
  size: { type: [Number, String], default: 18 },
  color: { type: String, default: 'currentColor' },
  strokeWidth: { type: [Number, String], default: 1.7 }
})

const icons = {
  dashboard:
    '<rect x="3" y="3" width="7.4" height="7.4" rx="1.8"/><rect x="13.6" y="3" width="7.4" height="7.4" rx="1.8"/><rect x="3" y="13.6" width="7.4" height="7.4" rx="1.8"/><rect x="13.6" y="13.6" width="7.4" height="7.4" rx="1.8"/>',
  receipt:
    '<path d="M6 3.2h12v17.6l-3-2-3 2-3-2-3 2V3.2z"/><path d="M9.2 8.2h5.6M9.2 12h5.6M9.2 15.8h3"/>',
  users:
    '<path d="M16 20.2v-1.6a4 4 0 0 0-4-4H7a4 4 0 0 0-4 4v1.6"/><circle cx="9.5" cy="7" r="3.4"/><path d="M18 4.1a3.3 3.3 0 0 1 0 6.2M21.5 20.2v-1.6a4 4 0 0 0-2.7-3.8"/>',
  compass:
    '<circle cx="12" cy="12" r="9"/><path d="M15.7 8.3l-2.1 5.3-5.3 2.1 2.1-5.3 5.3-2.1z"/>',
  bag:
    '<path d="M5.2 8h13.6l1 12.4H4.2L5.2 8z"/><path d="M8.6 8V5.9a3.4 3.4 0 0 1 6.8 0V8"/>',
  gift:
    '<rect x="3.2" y="8.2" width="17.6" height="12.6" rx="2.2"/><path d="M3.2 12.4h17.6M12 8.2v12.6"/><path d="M12 8.2S10.8 4.4 8.4 4.4a2.4 2.4 0 0 0 0 4.8H12M12 8.2s1.2-3.8 3.6-3.8a2.4 2.4 0 0 1 0 4.8H12"/>',
  message:
    '<path d="M20.4 14.9a3 3 0 0 1-3 3H8.2l-4.2 3V6.1a3 3 0 0 1 3-3h10.4a3 3 0 0 1 3 3v8.8z"/><path d="M8 9.4h8M8 12.9h5"/>',
  user:
    '<circle cx="12" cy="8" r="3.6"/><path d="M4.8 20.2c.6-3.6 3.4-5.7 7.2-5.7s6.6 2.1 7.2 5.7"/>',
  wallet:
    '<path d="M4 7.6A2.6 2.6 0 0 1 6.6 5H19v2.6"/><rect x="3" y="7.4" width="18" height="12.9" rx="2.6"/><path d="M16.4 13.9h2.6"/>',
  globe:
    '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.6 3.8 5.7 3.8 9S14.5 18.4 12 21c-2.5-2.6-3.8-5.7-3.8-9S9.5 5.6 12 3z"/>',
  settings:
    '<path d="M4 7h9.2M17.6 7H20M4 17h3.4M11.8 17H20"/><circle cx="15.4" cy="7" r="2.3"/><circle cx="9.6" cy="17" r="2.3"/>',
  search: '<circle cx="11" cy="11" r="7"/><path d="M20 20l-4.3-4.3"/>',
  bell:
    '<path d="M18 15.6V10a6 6 0 1 0-12 0v5.6L4.4 18.2h15.2L18 15.6z"/><path d="M10 21h4"/>',
  'chevron-down': '<path d="M6 9.4l6 6 6-6"/>',
  'chevron-up': '<path d="M6 14.6l6-6 6 6"/>',
  'chevron-left': '<path d="M14.6 6l-6 6 6 6"/>',
  'chevron-right': '<path d="M9.4 6l6 6-6 6"/>',
  'arrow-right': '<path d="M4.5 12h14M13 6.5l5.5 5.5L13 17.5"/>',
  'arrow-up': '<path d="M12 19V5M6 11l6-6 6 6"/>',
  'arrow-down': '<path d="M12 5v14M6 13l6 6 6-6"/>',
  'arrow-up-right': '<path d="M7 17L17.2 6.8M9.2 6.8h8v8"/>',
  'trending-up': '<path d="M3.2 17.2l5.9-5.9 4 4 7.4-7.4"/><path d="M15.4 7.9h5.1v5.1"/>',
  'trending-down': '<path d="M3.2 6.8l5.9 5.9 4-4 7.4 7.4"/><path d="M15.4 16.1h5.1v-5.1"/>',
  plus: '<path d="M12 5.2v13.6M5.2 12h13.6"/>',
  filter: '<path d="M3.2 5.2h17.6l-6.9 8v6.1l-3.8 1.9v-8L3.2 5.2z"/>',
  refresh:
    '<path d="M20.1 11.2a8.2 8.2 0 1 0-2.4 6.3"/><path d="M20.4 5.1v6.2h-6.2"/>',
  download: '<path d="M12 4.2v9.7M8 10.2l4 4 4-4"/><path d="M4.8 19.4h14.4"/>',
  eye: '<path d="M2.6 12S6.2 5.6 12 5.6 21.4 12 21.4 12 17.8 18.4 12 18.4 2.6 12 2.6 12z"/><circle cx="12" cy="12" r="2.9"/>',
  edit: '<path d="M4 20h4.1L20 8.1a2.9 2.9 0 0 0-4.1-4.1L4 16v4z"/><path d="M14.4 5.5l4.1 4.1"/>',
  check: '<path d="M5 12.6l4.5 4.5L19 7.1"/>',
  close: '<path d="M6.2 6.2l11.6 11.6M17.8 6.2L6.2 17.8"/>',
  'check-circle': '<circle cx="12" cy="12" r="9"/><path d="M8 12.3l2.7 2.7L16.2 9.5"/>',
  'x-circle': '<circle cx="12" cy="12" r="9"/><path d="M9.2 9.2l5.6 5.6M14.8 9.2l-5.6 5.6"/>',
  alert: '<path d="M12 3.2l9.3 16.9H2.7L12 3.2z"/><path d="M12 9.1v4.6M12 17.1v.1"/>',
  more: '<circle cx="5.4" cy="12" r="1.3" fill="currentColor" stroke="none"/><circle cx="12" cy="12" r="1.3" fill="currentColor" stroke="none"/><circle cx="18.6" cy="12" r="1.3" fill="currentColor" stroke="none"/>',
  star: '<path d="M12 3.6l2.65 5.5 5.95.82-4.3 4.2 1.05 5.98L12 17.25l-5.35 2.85 1.05-5.98-4.3-4.2 5.95-.82L12 3.6z"/>',
  'star-fill':
    '<path d="M12 3.6l2.65 5.5 5.95.82-4.3 4.2 1.05 5.98L12 17.25l-5.35 2.85 1.05-5.98-4.3-4.2 5.95-.82L12 3.6z"/>',
  shield:
    '<path d="M12 3.1l7.1 3v5.9c0 4.2-2.8 7.7-7.1 9.1-4.3-1.4-7.1-4.9-7.1-9.1V6.1l7.1-3z"/><path d="M9 12l2.2 2.2 4.2-4.3"/>',
  calendar:
    '<rect x="3.4" y="5" width="17.2" height="15.6" rx="2.6"/><path d="M3.4 10h17.2M8.2 3.1v3.8M15.8 3.1v3.8"/>',
  clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7.4V12l3.1 2"/>',
  phone:
    '<path d="M6.4 3.5h3l1.6 4-2.1 1.7a12.3 12.3 0 0 0 5.9 5.9l1.7-2.1 4 1.6v3a2.1 2.1 0 0 1-2.3 2.1A16.6 16.6 0 0 1 4.3 5.8a2.1 2.1 0 0 1 2.1-2.3z"/>',
  mail: '<rect x="3" y="5.2" width="18" height="13.6" rx="2.4"/><path d="M3.6 6.4L12 12.7l8.4-6.3"/>',
  logout:
    '<path d="M14.6 4.2h3.3A1.6 1.6 0 0 1 19.5 5.8v12.4a1.6 1.6 0 0 1-1.6 1.6h-3.3"/><path d="M10 8.2L6 12l4 3.8M6 12h8.6"/>',
  menu: '<path d="M4 7h16M4 12h16M4 17h16"/>',
  image:
    '<rect x="3.2" y="4.6" width="17.6" height="14.8" rx="2.4"/><circle cx="8.6" cy="9.8" r="1.7"/><path d="M4.1 17.6l5-5 4 4 3-3 3.8 3.8"/>',
  trash:
    '<path d="M4 7.2h16M9.2 7.2V4.8h5.6v2.4M6.6 7.2l1 13h8.8l1-13"/><path d="M10.1 10.8v5.6M13.9 10.8v5.6"/>',
  tag: '<path d="M11.3 3.2H3.2v8.1l9.9 9.9 8.1-8.1-9.9-9.9z"/><circle cx="7.3" cy="7.3" r="1.2"/>',
  pin: '<path d="M12 21s7-6 7-11a7 7 0 1 0-14 0c0 5 7 11 7 11z"/><circle cx="12" cy="10" r="2.6"/>',
  list: '<path d="M8.4 6.2h11.4M8.4 12h11.4M8.4 17.8h11.4"/><circle cx="4.4" cy="6.2" r="1.1" fill="currentColor" stroke="none"/><circle cx="4.4" cy="12" r="1.1" fill="currentColor" stroke="none"/><circle cx="4.4" cy="17.8" r="1.1" fill="currentColor" stroke="none"/>',
  pie: '<path d="M12 3.2a8.8 8.8 0 1 0 8.8 8.8H12V3.2z"/><path d="M15.4 3.9a8.8 8.8 0 0 1 4.7 4.7h-4.7V3.9z"/>',
  chart: '<path d="M4 20V4.6M4 20h16"/><path d="M8 16.3v-4.1M12.5 16.3V7.9M17 16.3v-6.1"/>',
  copy: '<rect x="8.6" y="8.6" width="11.8" height="11.8" rx="2.2"/><path d="M15.4 5.6V4.8a1.4 1.4 0 0 0-1.4-1.4H4.8A1.4 1.4 0 0 0 3.4 4.8V13a1.4 1.4 0 0 0 1.4 1.4h.8"/>',
  external:
    '<path d="M14 4.2h6v6M20 4.2l-8.6 8.6"/><path d="M18.2 14.2v4.1a1.7 1.7 0 0 1-1.7 1.7H5.7A1.7 1.7 0 0 1 4 18.3V7.5a1.7 1.7 0 0 1 1.7-1.7h4.1"/>',
  home: '<path d="M4 10.8l8-7 8 7v8.4a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2v-8.4z"/><path d="M9.6 21v-5.8h4.8V21"/>',
  lock: '<rect x="4.4" y="10.2" width="15.2" height="10.6" rx="2.4"/><path d="M8.2 10.2V7.6a3.8 3.8 0 0 1 7.6 0v2.6M12 14.4v2.6"/>',
  sparkle:
    '<path d="M12 3.4l1.7 5L18.6 10l-4.9 1.7-1.7 5-1.7-5L5.4 10l4.9-1.6L12 3.4z"/><path d="M18.4 16.2l.7 2 2 .7-2 .7-.7 2-.7-2-2-.7 2-.7.7-2z"/>',
  sun: '<circle cx="12" cy="12" r="4.2"/><path d="M12 2.6v2.2M12 19.2v2.2M2.6 12h2.2M19.2 12h2.2M5.4 5.4l1.6 1.6M17 17l1.6 1.6M18.6 5.4L17 7M7 17l-1.6 1.6"/>',
  info: '<circle cx="12" cy="12" r="9"/><path d="M12 11v5.4M12 7.6v.1"/>',
  briefcase:
    '<rect x="3.2" y="7.4" width="17.6" height="12.2" rx="2.4"/><path d="M9 7.4V5.6a1.8 1.8 0 0 1 1.8-1.8h2.4A1.8 1.8 0 0 1 15 5.6v1.8M3.4 12.4h17.2"/>',
  key: '<circle cx="8" cy="15.8" r="3.6"/><path d="M10.7 13.1L20 3.8M16.4 7.4l2.2 2.2M14 9.8l2.2 2.2"/>',
  chartline: '<path d="M3.6 19.4h16.8"/><path d="M3.6 15.2l4.2-4.5 3.4 3 3-3.6 5.8 1.5"/>'
}

const filledIcons = ['star-fill']
const markup = computed(() => icons[props.name] || icons.info)
const isFilled = computed(() => filledIcons.includes(props.name))
</script>
