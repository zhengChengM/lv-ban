const BASE = '/api'
const TOKEN_KEY = 'lvban_admin_token'

export function getToken() {
  return localStorage.getItem(TOKEN_KEY) || ''
}

export function setToken(token) {
  localStorage.setItem(TOKEN_KEY, token)
}

export function clearToken() {
  localStorage.removeItem(TOKEN_KEY)
}

function redirectLogin() {
  if (!window.location.hash.startsWith('#/login')) window.location.hash = '#/login'
}

export default async function request(path, { method = 'GET', body } = {}) {
  const headers = {}
  const token = getToken()
  if (token) headers.Authorization = `Bearer ${token}`
  if (body !== undefined) headers['Content-Type'] = 'application/json'

  let response
  try {
    response = await fetch(`${BASE}${path}`, {
      method,
      headers,
      body: body === undefined ? undefined : JSON.stringify(body)
    })
  } catch {
    throw new Error('网络请求失败，请确认后端服务已启动')
  }

  let payload = null
  try {
    payload = await response.json()
  } catch {
    payload = null
  }

  if (response.status === 401) {
    clearToken()
    redirectLogin()
  }

  const code = payload && payload.code
  if (!response.ok || (code !== undefined && code !== 0)) {
    throw new Error((payload && payload.message) || `请求失败（${response.status}）`)
  }
  return payload ? payload.data : null
}

export const get = (path) => request(path)

export const post = (path, body) => request(path, { method: 'POST', body })

export const put = (path, body) => request(path, { method: 'PUT', body })
