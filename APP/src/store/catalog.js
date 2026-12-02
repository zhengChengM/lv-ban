import { reactive } from 'vue'
import { get } from '@/utils/request'

/** 城市 / 地陪等公共目录数据 */
export const citiesStore = reactive({
  list: [],
  loaded: false
})

export const guidesStore = reactive({
  list: [],
  loaded: false
})

const fallbackGuide = {
  id: '',
  name: '旅伴地陪',
  avatar: '/static/art/avatar-lin.svg',
  city: '成都',
  rating: 0,
  reviews: 0,
  orders: 0
}

export function findGuide(id) {
  return guidesStore.list.find((item) => item.id === id) || guidesStore.list[0] || fallbackGuide
}

export async function loadCities() {
  const list = await get('/api/cities')
  citiesStore.list = Array.isArray(list) ? list : []
  citiesStore.loaded = true
  return citiesStore.list
}

export async function loadGuides(city) {
  const list = await get('/api/guides', city ? { city } : undefined)
  guidesStore.list = Array.isArray(list) ? list : []
  guidesStore.loaded = true
  return guidesStore.list
}

export async function loadCatalog() {
  const [cities, guides] = await Promise.allSettled([loadCities(), loadGuides()])
  if (cities.status === 'rejected' && guides.status === 'rejected') {
    throw cities.reason
  }
  return { cities: citiesStore.list, guides: guidesStore.list }
}
