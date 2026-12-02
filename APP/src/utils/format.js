export const pad = (n) => String(n).padStart(2, '0')

export function formatPrice(value) {
  const v = Number(value) || 0
  return Number.isInteger(v) ? String(v) : v.toFixed(2)
}

export function formatMoney(value) {
  const v = Number(value) || 0
  return v.toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

export function maskPhone(phone = '') {
  if (phone.length !== 11) return phone
  return `${phone.slice(0, 3)}****${phone.slice(7)}`
}

function parseTime(str) {
  if (!str) return Date.now()
  return new Date(String(str).replace(/-/g, '/')).getTime()
}

export function timeAgo(str) {
  const diff = Date.now() - parseTime(str)
  if (diff < 60 * 1000) return '刚刚'
  if (diff < 60 * 60 * 1000) return `${Math.floor(diff / 60000)} 分钟前`
  if (diff < 24 * 60 * 60 * 1000) return `${Math.floor(diff / 3600000)} 小时前`
  if (diff < 7 * 24 * 60 * 60 * 1000) return `${Math.floor(diff / 86400000)} 天前`
  return String(str).slice(5, 10)
}

export function formatDate(date = new Date()) {
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}`
}

export function formatDateTime(date = new Date()) {
  return `${formatDate(date)} ${pad(date.getHours())}:${pad(date.getMinutes())}`
}

export function offsetDate(offset = 1) {
  const d = new Date()
  d.setDate(d.getDate() + offset)
  return formatDate(d)
}

export function weekdayLabel(dateStr) {
  const d = new Date(String(dateStr).replace(/-/g, '/'))
  const map = ['周日', '周一', '周二', '周三', '周四', '周五', '周六']
  return map[d.getDay()]
}

export function createOrderNo() {
  const d = new Date()
  return `LB${d.getFullYear()}${pad(d.getMonth() + 1)}${pad(d.getDate())}${String(
    Math.floor(Math.random() * 9000) + 1000
  )}`
}

export const ORDER_STATUS = {
  0: {
    label: '待支付',
    color: '#D99A2B',
    bg: '#FCF2DF',
    desc: '请尽快完成支付，超时将自动取消',
    icon: 'clock'
  },
  1: {
    label: '待服务',
    color: '#3B7C89',
    bg: '#EAF3F5',
    desc: '地陪已确认，请按预约时间开始行程',
    icon: 'calendar'
  },
  2: {
    label: '服务中',
    color: '#2F9E6B',
    bg: '#EAF6F0',
    desc: '行程进行中，如需帮助请随时联系',
    icon: 'navigation'
  },
  3: {
    label: '待评价',
    color: '#E8603C',
    bg: '#FDEEE8',
    desc: '服务已结束，聊聊这次体验',
    icon: 'star'
  },
  4: {
    label: '已完成',
    color: '#8C847A',
    bg: '#F2EEE8',
    desc: '感谢你选择旅伴',
    icon: 'check-circle'
  },
  5: {
    label: '已取消',
    color: '#B7AFA4',
    bg: '#F2EEE8',
    desc: '订单已关闭',
    icon: 'close'
  }
}

export function statusMeta(status) {
  return ORDER_STATUS[status] || ORDER_STATUS[5]
}

export function toast(title, icon = 'none') {
  uni.showToast({ title, icon, duration: 1800 })
}

export function confirm(content, title = '提示') {
  return new Promise((resolve) => {
    uni.showModal({
      title,
      content,
      confirmColor: '#E8603C',
      success: (res) => resolve(!!res.confirm),
      fail: () => resolve(false)
    })
  })
}
