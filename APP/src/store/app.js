import { reactive, computed } from 'vue'
import { skins, defaultSkin, buildThemeVars } from '@/styles/theme/tokens'
import { get, post } from '@/utils/request'
import { userStore, loadMe, loadApplyStatus } from '@/store/user'
import { loadOrders } from '@/store/order'
import { loadWallet } from '@/store/wallet'

const SKIN_KEY = 'lvban_skin'
const CITY_KEY = 'lvban_city'
const TAB_ICONS = ['home', 'community', 'order', 'mine']

export const appStore = reactive({
  city: uni.getStorageSync(CITY_KEY) || '成都',
  located: false,
  locTipVisible: false,
  locTipClosed: false,
  skin: uni.getStorageSync(SKIN_KEY) || defaultSkin,
  unread: 0,
  orderTab: null,
  notifications: []
})

/** 页面根节点绑定该变量，即可让整页跟随皮肤 */
export const themeVars = computed(() => buildThemeVars(appStore.skin))

export const currentSkin = computed(() => skins[appStore.skin] || skins[defaultSkin])

function syncTabBar() {
  const skin = skins[appStore.skin] || skins[defaultSkin]
  const fail = () => {}
  uni.setTabBarStyle({
    color: '#A39C93',
    selectedColor: skin.primary,
    backgroundColor: '#FFFFFF',
    borderStyle: 'white',
    fail
  })
  TAB_ICONS.forEach((name, index) => {
    uni.setTabBarItem({
      index,
      iconPath: `/static/tabbar/${name}.png`,
      selectedIconPath: `/static/tabbar/${name}-on-${appStore.skin}.png`,
      fail
    })
  })
}

export function initTheme() {
  const saved = uni.getStorageSync(SKIN_KEY)
  if (saved && skins[saved]) appStore.skin = saved
  setTimeout(syncTabBar, 50)
}

export function setSkin(key) {
  if (!skins[key]) return
  appStore.skin = key
  uni.setStorageSync(SKIN_KEY, key)
  syncTabBar()
}

export function setCity(name) {
  appStore.city = name
  uni.setStorageSync(CITY_KEY, name)
}

export function closeLocTip() {
  appStore.locTipVisible = false
  appStore.locTipClosed = true
}

/** 启动时尝试定位，失败或超时则给出引导，不阻塞页面 */
export function detectLocation() {
  return new Promise((resolve) => {
    let settled = false
    const finish = (ok) => {
      if (settled) return
      settled = true
      clearTimeout(timer)
      appStore.located = ok
      if (ok) {
        appStore.locTipVisible = false
        setCity('成都')
      } else if (!appStore.locTipClosed) {
        appStore.locTipVisible = true
      }
      resolve(ok)
    }
    const timer = setTimeout(() => finish(false), 2600)
    uni.getLocation({
      type: 'wgs84',
      success: () => finish(true),
      fail: () => finish(false)
    })
  })
}

/* ---------------- 接口数据 ---------------- */

function syncUnread() {
  appStore.unread = appStore.notifications.filter((item) => !item.read).length
}

export async function loadNotifications() {
  const list = await get('/api/notifications')
  appStore.notifications = Array.isArray(list) ? list : []
  syncUnread()
  return appStore.notifications
}

/** 单条标记已读 */
export async function markNotificationRead(id) {
  const item = await post(`/api/notifications/${id}/read`)
  const index = appStore.notifications.findIndex((row) => row.id === id)
  if (index >= 0) appStore.notifications.splice(index, 1, item)
  syncUnread()
  return item
}

/** 全部标记已读 */
export async function markAllNotificationsRead() {
  await post('/api/notifications/read-all')
  appStore.notifications.forEach((item) => {
    item.read = true
  })
  syncUnread()
}

/** 登录后同步「我的」相关数据 */
export async function syncUserData() {
  if (!userStore.loggedIn) return
  await Promise.allSettled([loadMe(), loadOrders(), loadWallet(), loadApplyStatus(), loadNotifications()])
}
