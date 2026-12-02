import { reactive, computed } from 'vue'
import { get, post } from '@/utils/request'

export const orderStore = reactive({
  list: []
})

function upsert(order) {
  const index = orderStore.list.findIndex((item) => item.id === order.id)
  if (index > -1) orderStore.list[index] = order
  else orderStore.list.unshift(order)
}

export function findOrder(id) {
  return orderStore.list.find((item) => item.id === id) || null
}

export async function loadOrders(status) {
  const list = await get('/api/orders', { status })
  orderStore.list = Array.isArray(list) ? list : []
  return orderStore.list
}

export async function loadOrder(id) {
  const order = await get(`/api/orders/${id}`)
  upsert(order)
  return order
}

export async function createOrder({ goodsId, date, people, note, address, couponId }) {
  const order = await post('/api/orders', {
    goodsId,
    date,
    people,
    note: note || '',
    address: address || '',
    couponId: couponId || ''
  })
  orderStore.list.unshift(order)
  return order
}

export async function payOrder(id, channel = '微信支付') {
  const order = await post(`/api/orders/${id}/pay`, undefined, { channel })
  upsert(order)
  return order
}

export async function cancelOrder(id, reason = '游客取消') {
  const order = await post(`/api/orders/${id}/cancel`, undefined, { reason })
  upsert(order)
  return order
}

export async function startService(id) {
  const order = await post(`/api/orders/${id}/start`)
  upsert(order)
  return order
}

export async function finishService(id) {
  const order = await post(`/api/orders/${id}/finish`)
  upsert(order)
  return order
}

export async function reviewOrder(id, { rating, content }) {
  const order = await post(`/api/orders/${id}/review`, { rating, content })
  upsert(order)
  return order
}

export const orderCounts = computed(() => {
  const counts = { 0: 0, 1: 0, 2: 0, 3: 0, 4: 0 }
  orderStore.list.forEach((item) => {
    if (counts[item.status] !== undefined) counts[item.status] += 1
  })
  return counts
})

export const totalPaid = computed(() =>
  orderStore.list
    .filter((item) => [1, 2, 3, 4].includes(item.status))
    .reduce((sum, item) => sum + item.price, 0)
)
