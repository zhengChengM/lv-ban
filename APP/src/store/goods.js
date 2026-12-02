import { reactive, computed } from 'vue'
import { get, post, put } from '@/utils/request'

export const goodsStore = reactive({
  /** 线上商品 */
  list: [],
  /** 我发布的服务（含待审核 / 已下架） */
  mine: []
})

export const myGoods = computed(() => goodsStore.mine)

export const onlineGoods = computed(() => goodsStore.list.filter((item) => item.online))

function upsert(list, item) {
  const index = list.findIndex((row) => row.id === item.id)
  if (index > -1) list[index] = { ...list[index], ...item }
  else list.push(item)
}

export function findGoods(id) {
  return (
    goodsStore.list.find((item) => item.id === id) ||
    goodsStore.mine.find((item) => item.id === id) ||
    null
  )
}

export async function loadGoods({ city, keyword, type } = {}) {
  const data = await get('/api/goods', { city, keyword, type, page: 1, pageSize: 50 })
  goodsStore.list = data.list || []
  return goodsStore.list
}

export async function loadMyGoods() {
  const data = await get('/api/goods', { mine: 1, page: 1, pageSize: 50 })
  goodsStore.mine = data.list || []
  return goodsStore.mine
}

export async function loadGoodsDetail(id) {
  const goods = await get(`/api/goods/${id}`)
  upsert(goods.online ? goodsStore.list : goodsStore.mine, goods)
  return goods
}

export async function loadGoodsReviews(id) {
  const list = await get(`/api/goods/${id}/reviews`)
  return Array.isArray(list) ? list : []
}

export function goodsByCity(city) {
  return goodsStore.list.filter((item) => item.online && (item.region || []).includes(city))
}

/** C 端没有上下架接口，仅保留本地展示状态 */
export function toggleGoodsOnline(id) {
  const goods = findGoods(id)
  if (!goods || goods.forcedOff) return
  goods.online = !goods.online
}

export async function saveGoods(payload) {
  const region = payload.region || []
  const body = {
    title: payload.title,
    type: payload.type,
    price: Number(payload.price) || 0,
    unit: payload.unit,
    duration: payload.duration,
    city: payload.city || region[0] || '',
    region,
    cover: payload.cover || (payload.images && payload.images[0]) || '',
    images: payload.images || [],
    description: payload.desc || '',
    includes: payload.includes || [],
    excludes: payload.excludes || [],
    rules: payload.rules || ['可提前 24 小时免费取消'],
    notice: payload.notice || '',
    serviceArea: payload.serviceArea || region.join(' / ')
  }
  const saved = payload.id
    ? await put(`/api/goods/${payload.id}`, body)
    : await post('/api/goods', body)
  await Promise.allSettled([loadGoods(), loadMyGoods()])
  return saved
}
