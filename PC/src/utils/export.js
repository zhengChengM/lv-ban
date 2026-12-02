import { getToken } from '@/utils/request'

/** 下载后端生成的 CSV，浏览器直接触发保存 */
export async function downloadCsv(path, filename) {
  const response = await fetch(`/api${path}`, {
    headers: { Authorization: `Bearer ${getToken()}` }
  })
  if (!response.ok) {
    throw new Error(`导出失败（${response.status}）`)
  }
  const blob = await response.blob()
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = filename
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
  URL.revokeObjectURL(url)
}
