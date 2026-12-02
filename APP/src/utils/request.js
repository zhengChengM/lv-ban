const BASE_URL = import.meta.env.VITE_API_BASE || 'http://127.0.0.1:8000'

export const TOKEN_KEY = 'lvban_token'

export function getToken() {
  return uni.getStorageSync(TOKEN_KEY) || ''
}

/** 后端静态资源（/uploads/xxx）补全为绝对地址，本地 /static 图片保持原样 */
export function assetUrl(path) {
  if (!path) return ''
  if (/^(https?:|data:|blob:)/.test(path)) return path
  return path.startsWith('/uploads/') ? `${BASE_URL}${path}` : path
}

function buildUrl(url, query) {
  const full = url.startsWith('http') ? url : `${BASE_URL}${url}`
  if (!query) return full
  const params = Object.keys(query)
    .filter((key) => query[key] !== undefined && query[key] !== null && query[key] !== '')
    .map((key) => `${encodeURIComponent(key)}=${encodeURIComponent(query[key])}`)
  if (!params.length) return full
  return `${full}${full.includes('?') ? '&' : '?'}${params.join('&')}`
}

export function request(url, { method = 'GET', data, query } = {}) {
  return new Promise((resolve, reject) => {
    const token = getToken()
    uni.request({
      url: buildUrl(url, query),
      method,
      data,
      timeout: 15000,
      header: {
        'Content-Type': 'application/json',
        ...(token ? { Authorization: `Bearer ${token}` } : {})
      },
      success: (res) => {
        const body = res.data || {}
        if (res.statusCode === 401) {
          uni.removeStorageSync(TOKEN_KEY)
          reject(new Error(body.message || '登录已失效，请重新登录'))
          return
        }
        if (res.statusCode >= 200 && res.statusCode < 300 && body.code === 0) {
          resolve(body.data)
          return
        }
        reject(new Error(body.message || `请求失败（${res.statusCode}）`))
      },
      fail: () => reject(new Error('网络连接失败，请稍后重试'))
    })
  })
}

export const get = (url, query) => request(url, { query })
export const post = (url, data, query) => request(url, { method: 'POST', data, query })
export const put = (url, data) => request(url, { method: 'PUT', data })

/** 上传本地文件，返回 { url } */
export function upload(filePath) {
  return new Promise((resolve, reject) => {
    const token = getToken()
    uni.uploadFile({
      url: `${BASE_URL}/api/uploads`,
      filePath,
      name: 'file',
      header: token ? { Authorization: `Bearer ${token}` } : {},
      success: (res) => {
        let body = {}
        try {
          body = JSON.parse(res.data)
        } catch (err) {
          body = {}
        }
        if (res.statusCode >= 200 && res.statusCode < 300 && body.code === 0) {
          resolve(body.data)
          return
        }
        reject(new Error(body.message || `上传失败（${res.statusCode}）`))
      },
      fail: () => reject(new Error('图片上传失败，请稍后重试'))
    })
  })
}
