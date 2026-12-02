export const pad = (n) => String(n).padStart(2, '0')

export function formatMoney(value, withSymbol = true) {
  const number = Number(value) || 0
  const text = number.toLocaleString('zh-CN', {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2
  })
  return withSymbol ? `¥${text}` : text
}

export function formatAmount(value) {
  const number = Number(value) || 0
  return number.toLocaleString('zh-CN', {
    minimumFractionDigits: Number.isInteger(number) ? 0 : 2,
    maximumFractionDigits: 2
  })
}

export function formatCompact(value) {
  const number = Number(value) || 0
  if (Math.abs(number) >= 10000) {
    const short = number / 10000
    return `${short >= 100 ? Math.round(short) : short.toFixed(1)}万`
  }
  return formatAmount(number)
}

export function maskPhone(phone = '') {
  if (phone.length !== 11) return phone
  return `${phone.slice(0, 3)}****${phone.slice(7)}`
}

export function formatDate(date = new Date()) {
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}`
}

export function formatDateTime(date = new Date()) {
  return `${formatDate(date)} ${pad(date.getHours())}:${pad(date.getMinutes())}`
}

export function nowText() {
  return formatDateTime(new Date())
}

export function timeAgo(input) {
  if (!input) return ''
  const time = new Date(String(input).replace(/-/g, '/')).getTime()
  const diff = Date.now() - time
  if (diff < 60 * 1000) return '刚刚'
  if (diff < 60 * 60 * 1000) return `${Math.floor(diff / 60000)} 分钟前`
  if (diff < 24 * 60 * 60 * 1000) return `${Math.floor(diff / 3600000)} 小时前`
  if (diff < 7 * 24 * 60 * 60 * 1000) return `${Math.floor(diff / 86400000)} 天前`
  return String(input).slice(5, 10)
}

export function percent(value, total) {
  if (!total) return 0
  return Math.round((value / total) * 1000) / 10
}
