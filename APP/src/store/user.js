import { reactive, computed } from 'vue'
import { get, post, put } from '@/utils/request'
import { formatDateTime } from '@/utils/format'

const TOKEN_KEY = 'lvban_token'
const ROLE_KEY = 'lvban_role'
const PHONE_KEY = 'lvban_phone'
const GUIDE_KEY = 'lvban_guide_id'
const APPLY_KEY = 'lvban_apply_status'
const APPLY_REASON_KEY = 'lvban_apply_reason'
const APPLY_TIME_KEY = 'lvban_apply_time'

/** 演示身份的基础资料，接口数据缺失时兜底 */
const profiles = {
  tourist: {
    roleName: '游客',
    name: '沈知夏',
    avatar: '/static/art/avatar-tourist.svg',
    phone: '13800138000',
    badge: '旅行者',
    bio: '喜欢在陌生城市散步的人'
  },
  guide: {
    roleName: '地陪',
    name: '林小满',
    avatar: '/static/art/avatar-lin.svg',
    phone: '13900139000',
    badge: '认证地陪',
    bio: '成都土著 · 5 年地陪 · 在老巷子里长大'
  }
}

export const userStore = reactive({
  loggedIn: !!uni.getStorageSync(TOKEN_KEY),
  role: uni.getStorageSync(ROLE_KEY) || 'tourist',
  phone: uni.getStorageSync(PHONE_KEY) || '',
  guideId: uni.getStorageSync(GUIDE_KEY) || '',
  name: '',
  nickname: '',
  avatar: '',
  gender: '女',
  roleName: '',
  badge: '',
  bio: '',
  applyStatus: uni.getStorageSync(APPLY_KEY) || 'none',
  applyReason: uni.getStorageSync(APPLY_REASON_KEY) || '',
  applyTime: uni.getStorageSync(APPLY_TIME_KEY) || '',
  faceVerified: false,
  applyForm: null
})

export const profile = computed(() => {
  // 未绑定真实地陪账号时，地陪视角沿用演示资料
  const demoGuide = userStore.role === 'guide' && !userStore.guideId
  const base = demoGuide ? profiles.guide : profiles[userStore.role] || profiles.tourist
  return {
    roleName: demoGuide ? base.roleName : userStore.roleName || base.roleName,
    name: demoGuide ? base.name : userStore.nickname || userStore.name || base.name,
    avatar: demoGuide ? base.avatar : userStore.avatar || base.avatar,
    phone: userStore.phone || base.phone,
    badge: demoGuide ? base.badge : userStore.badge || base.badge,
    bio: demoGuide ? base.bio : userStore.bio || base.bio
  }
})

export const isGuide = computed(() => userStore.role === 'guide')

function persistApply() {
  uni.setStorageSync(APPLY_KEY, userStore.applyStatus)
  uni.setStorageSync(APPLY_REASON_KEY, userStore.applyReason)
  uni.setStorageSync(APPLY_TIME_KEY, userStore.applyTime)
}

function applySession(data) {
  if (data.token) uni.setStorageSync(TOKEN_KEY, data.token)
  userStore.loggedIn = true

  const user = data.user || {}
  const info = data.profile || {}
  if (user.name) userStore.name = user.name
  if (user.avatar) userStore.avatar = user.avatar
  if (user.phone) userStore.phone = user.phone
  if (user.gender) userStore.gender = user.gender
  if (user.bio) userStore.bio = user.bio
  if (user.badge) userStore.badge = user.badge

  if (info.name) userStore.name = info.name
  if (info.avatar) userStore.avatar = info.avatar
  if (info.phone) userStore.phone = info.phone
  if (info.roleName) userStore.roleName = info.roleName
  if (info.badge) userStore.badge = info.badge
  if (info.bio) userStore.bio = info.bio

  userStore.guideId = data.guideId || user.guideId || ''
  if (userStore.guideId) {
    uni.setStorageSync(GUIDE_KEY, userStore.guideId)
    userStore.role = 'guide'
    uni.setStorageSync(ROLE_KEY, 'guide')
  }
  if (userStore.phone) uni.setStorageSync(PHONE_KEY, userStore.phone)
}

function resetSession() {
  userStore.loggedIn = false
  userStore.role = 'tourist'
  userStore.phone = ''
  userStore.guideId = ''
  userStore.name = ''
  userStore.nickname = ''
  userStore.avatar = ''
  userStore.roleName = ''
  userStore.badge = ''
  userStore.bio = ''
  userStore.applyStatus = 'none'
  userStore.applyReason = ''
  userStore.applyTime = ''
  userStore.applyForm = null
  ;[TOKEN_KEY, ROLE_KEY, PHONE_KEY, GUIDE_KEY, APPLY_KEY, APPLY_REASON_KEY, APPLY_TIME_KEY].forEach(
    (key) => uni.removeStorageSync(key)
  )
}

export async function login(phone, code = '123456') {
  const data = await post('/api/auth/login', { phone, code })
  applySession(data)
  return data
}

export async function loadMe() {
  if (!userStore.loggedIn) return null
  try {
    const data = await get('/api/auth/me')
    applySession(data)
    return data
  } catch (err) {
    if (!uni.getStorageSync(TOKEN_KEY)) resetSession()
    throw err
  }
}

export async function logout() {
  try {
    await post('/api/auth/logout')
  } catch (err) {
    // 退出登录失败也要清掉本地登录态
  }
  resetSession()
}

export function switchRole(role) {
  userStore.role = role
  uni.setStorageSync(ROLE_KEY, role)
}

export async function updateProfile(payload) {
  if (payload.nickname !== undefined) userStore.nickname = payload.nickname
  if (payload.gender !== undefined) userStore.gender = payload.gender
  if (payload.avatar !== undefined) userStore.avatar = payload.avatar
  if (payload.bio !== undefined) userStore.bio = payload.bio
  if (!userStore.loggedIn) return null

  const user = await put('/api/auth/profile', {
    nickname: payload.nickname,
    gender: payload.gender,
    avatar: payload.avatar,
    bio: payload.bio
  })
  if (user.name) userStore.name = user.name
  if (user.avatar) userStore.avatar = user.avatar
  if (user.gender) userStore.gender = user.gender
  if (user.bio) userStore.bio = user.bio
  return user
}

export async function submitApply(form) {
  userStore.applyForm = form
  const info = profile.value
  const data = await post('/api/guides/apply', {
    name: info.name,
    phone: info.phone,
    city: (form.regions && form.regions[0]) || uni.getStorageSync('lvban_city') || '成都',
    years: Number(form.years) || 0,
    tags: form.times || [],
    intro: form.intro || '',
    experience: form.experience || '',
    avatar: info.avatar,
    docs: [...(form.idFront || []), ...(form.idBack || [])]
  })
  userStore.applyStatus = data.status || 'pending'
  userStore.applyReason = ''
  userStore.applyTime = formatDateTime()
  persistApply()
  return data
}

export async function loadApplyStatus() {
  if (!userStore.loggedIn) {
    userStore.applyStatus = 'none'
    userStore.applyReason = ''
    userStore.applyTime = ''
    return { status: 'none', reason: '', time: '' }
  }
  const data = await get('/api/guides/apply/status')
  userStore.applyStatus = data.status || 'none'
  userStore.applyReason = data.reason || ''
  userStore.applyTime = data.time || ''
  persistApply()
  return data
}

export const APPLY_STATUS = {
  none: { label: '未申请', color: '#8C847A', desc: '提交资料，成为旅伴认证地陪' },
  pending: { label: '审核中', color: '#D99A2B', desc: '资料已提交，预计 1-2 个工作日内完成审核' },
  approved: { label: '已通过', color: '#2F9E6B', desc: '你已成为认证地陪，可以发布服务' },
  rejected: { label: '已驳回', color: '#D6453D', desc: '资料需要修改，请查看原因后重新提交' }
}
