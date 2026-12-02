import { reactive } from 'vue'
import request, { getToken, setToken, clearToken } from '@/utils/request'

export const session = reactive({
  token: getToken(),
  admin: {
    id: '',
    name: '',
    role: '',
    avatar: '',
    phone: ''
  }
})

function applyAdmin(admin) {
  if (!admin) return
  session.admin = {
    id: admin.id || '',
    name: admin.name || '',
    role: admin.role || '',
    avatar: admin.avatar || '',
    phone: admin.phone || ''
  }
}

export async function login(phone, code) {
  const data = await request('/admin/auth/login', { method: 'POST', body: { phone, code } })
  session.token = data.token
  setToken(data.token)
  applyAdmin(data.admin)
  return data.admin
}

export function logout() {
  session.token = ''
  clearToken()
}

export async function loadMe() {
  const admin = await request('/admin/auth/me')
  applyAdmin(admin)
  return admin
}
