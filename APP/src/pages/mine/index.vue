<template>
  <view class="page" :style="themeVars">
    <view class="head">
      <view class="head__top">
        <text class="head__eyebrow">MY LVBAN</text>
        <view class="head__actions">
          <view class="icon-btn" @tap="notify">
            <lb-icon name="message" :size="32" color="#4B453D" />
            <view v-if="appStore.unread" class="icon-btn__dot" />
          </view>
          <view class="icon-btn" @tap="goProfile">
            <lb-icon name="sliders" :size="32" color="#4B453D" />
          </view>
        </view>
      </view>

      <view class="profile">
        <lb-avatar :src="profile.avatar" :name="profile.name" :size="124" ring />
        <view class="profile__body">
          <view class="profile__row">
            <text class="profile__name">{{ userStore.loggedIn ? profile.name : '你好，旅行者' }}</text>
            <lb-tag v-if="userStore.loggedIn" type="soft" size="sm">{{ profile.badge }}</lb-tag>
          </view>
          <text class="profile__meta">
            {{ userStore.loggedIn ? maskPhone(profile.phone) : '登录后记录你的每一段旅程' }}
          </text>
          <text v-if="userStore.loggedIn" class="profile__bio">{{ profile.bio }}</text>
        </view>
        <lb-button v-if="!userStore.loggedIn" size="sm" @tap="goLogin">登录</lb-button>
        <view v-else class="profile__edit" @tap="goProfile">
          <lb-icon name="edit" :size="26" color="var(--brand-primary)" />
        </view>
      </view>
    </view>

    <view class="body">
      <view class="stats">
        <view v-for="item in stats" :key="item.label" class="stat" @tap="handleStat(item)">
          <text class="stat__value">{{ item.value }}</text>
          <text class="stat__label">{{ item.label }}</text>
        </view>
      </view>

      <view v-if="isGuide && userStore.loggedIn" class="card">
        <view class="card__head">
          <text class="card__title">地陪工作台</text>
          <text class="card__hint">今日待服务 {{ orderCounts[1] }} 单</text>
        </view>
        <view class="grid">
          <view v-for="entry in guideEntries" :key="entry.label" class="grid__item" @tap="go(entry.url)">
            <view class="grid__icon">
              <lb-icon :name="entry.icon" :size="36" color="var(--brand-primary)" />
            </view>
            <text class="grid__label">{{ entry.label }}</text>
          </view>
        </view>
      </view>

      <view v-else class="banner" @tap="goApply">
        <view class="banner__body">
          <text class="banner__eyebrow">BECOME A GUIDE</text>
          <text class="banner__title">成为旅伴地陪</text>
          <text class="banner__desc">把熟悉的城市，讲给远方的人听</text>
          <view v-if="userStore.loggedIn && userStore.applyStatus !== 'none'" class="banner__status">
            <view class="banner__dot" :style="{ background: applyMeta.color }" />
            <text>{{ applyMeta.label }} · {{ applyMeta.desc }}</text>
          </view>
        </view>
        <view class="banner__arrow">
          <lb-icon name="arrow-right" :size="30" color="#FFFFFF" />
        </view>
      </view>

      <view class="card card--list">
        <lb-cell title="我的订单" icon="receipt" :value="`${orderStore.list.length} 笔`" @tap="goOrders(null)" />
        <lb-cell
          v-if="isGuide"
          title="我的商品"
          icon="bag"
          :value="`${myGoods.length} 个`"
          @tap="go('/pages/mine/goods')"
        />
        <lb-cell
          v-if="isGuide"
          title="我的钱包"
          icon="wallet"
          :value="`¥${formatMoney(walletStore.balance)}`"
          @tap="go('/pages/mine/wallet')"
        />
        <lb-cell title="入驻进度" icon="shield" :value="applyMeta.label" @tap="goApply" />
        <lb-cell v-if="isGuide" title="档期管理" icon="clock" @tap="go('/pages/mine/schedule')" />
        <lb-cell title="我的收藏" icon="heart" @tap="go('/pages/mine/favorites')" />
        <lb-cell title="浏览足迹" icon="compass" @tap="go('/pages/mine/footprints')" />
        <lb-cell title="优惠券" icon="ticket" value="领券中心" @tap="go('/pages/coupon/index')" />
        <lb-cell title="常用城市" icon="location" :value="appStore.city" @tap="goCity" />
      </view>

      <view class="card">
        <view class="card__head">
          <text class="card__title">主题风格</text>
          <text class="card__hint">切换后实时生效</text>
        </view>
        <view class="skins">
          <view
            v-for="(skin, key) in skins"
            :key="key"
            class="skin"
            :class="{ 'is-active': appStore.skin === key }"
            @tap="chooseSkin(key)"
          >
            <view class="skin__swatch" :style="{ background: skin.gradient }">
              <lb-icon v-if="appStore.skin === key" name="check" :size="28" color="#FFFFFF" />
            </view>
            <text class="skin__name">{{ skin.name }}</text>
            <text class="skin__desc">{{ skin.desc }}</text>
          </view>
        </view>
      </view>

      <view class="card card--list">
        <lb-cell
          title="消息通知"
          icon="message"
          :value="appStore.unread ? `${appStore.unread} 条未读` : '暂无未读'"
          @tap="notify"
        />
        <lb-cell title="意见反馈" icon="edit" value="客服 1 个工作日内回复" @tap="go('/pages/mine/feedback')" />
        <lb-cell title="隐私与安全" icon="lock" @tap="privacy" />
        <lb-cell title="关于旅伴" icon="compass" value="v1.0.0" @tap="about" />
      </view>

      <view class="role-demo">
        <text class="role-demo__label">演示身份（体验游客 / 地陪双端）</text>
        <view class="role-demo__seg">
          <view :class="{ 'is-active': !isGuide }" @tap="setRole('tourist')">游客</view>
          <view :class="{ 'is-active': isGuide }" @tap="setRole('guide')">地陪</view>
        </view>
      </view>

      <lb-button v-if="userStore.loggedIn" variant="ghost" block icon="logout" @tap="handleLogout">退出登录</lb-button>

      <view class="version">
        <text>旅伴 LVBAN · v1.0.0</text>
        <text class="version__sub">和本地人一起旅行</text>
      </view>
    </view>
  </view>
</template>

<script setup>
import { computed } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { appStore, themeVars, setSkin, syncUserData } from '@/store/app'
import { userStore, profile, isGuide, switchRole, logout, APPLY_STATUS } from '@/store/user'
import { orderStore, orderCounts } from '@/store/order'
import { myGoods } from '@/store/goods'
import { walletStore } from '@/store/wallet'
import { skins } from '@/styles/theme/tokens'
import { formatMoney, maskPhone, toast, confirm } from '@/utils/format'

const applyMeta = computed(() =>
  isGuide.value ? APPLY_STATUS.approved : APPLY_STATUS[userStore.applyStatus] || APPLY_STATUS.none
)

onShow(() => {
  syncUserData().catch(() => {})
})

const guideEntries = [
  { label: '我的商品', icon: 'bag', url: '/pages/mine/goods' },
  { label: '发布服务', icon: 'plus', url: '/pages/goods/edit' },
  { label: '我的钱包', icon: 'wallet', url: '/pages/mine/wallet' },
  { label: '入驻资料', icon: 'shield', url: '/pages/mine/apply' }
]

const stats = computed(() => {
  if (isGuide.value) {
    return [
      { label: '待服务', value: orderCounts.value[1], status: 1 },
      { label: '服务中', value: orderCounts.value[2], status: 2 },
      { label: '待评价', value: orderCounts.value[3], status: 3 },
      { label: '钱包余额', value: formatMoney(walletStore.balance), action: 'wallet' }
    ]
  }
  return [
    { label: '待支付', value: orderCounts.value[0], status: 0 },
    { label: '待服务', value: orderCounts.value[1], status: 1 },
    { label: '待评价', value: orderCounts.value[3], status: 3 },
    { label: '已完成', value: orderCounts.value[4], status: 4 }
  ]
})

function chooseSkin(key) {
  setSkin(key)
  toast(`已切换为${skins[key].name}`)
}

function goOrders(status) {
  if (!userStore.loggedIn) {
    goLogin()
    return
  }
  appStore.orderTab = status === null || status === undefined ? 'all' : status
  uni.switchTab({ url: '/pages/order/index' })
}

function handleStat(item) {
  if (!userStore.loggedIn) {
    goLogin()
    return
  }
  if (item.action === 'wallet') {
    uni.navigateTo({ url: '/pages/mine/wallet' })
    return
  }
  goOrders(item.status)
}

function go(url) {
  uni.navigateTo({ url })
}

function goProfile() {
  if (!userStore.loggedIn) {
    goLogin()
    return
  }
  uni.navigateTo({ url: '/pages/mine/profile' })
}

function goLogin() {
  uni.navigateTo({ url: '/pages/login/index' })
}

function goApply() {
  if (!userStore.loggedIn) {
    goLogin()
    return
  }
  uni.navigateTo({ url: '/pages/mine/apply' })
}

function goCity() {
  uni.navigateTo({ url: '/pages/city/index' })
}

function notify() {
  uni.navigateTo({ url: '/pages/mine/notifications' })
}

function privacy() {
  uni.navigateTo({ url: '/pages/mine/privacy' })
}

function about() {
  toast('旅伴 v1.0.0 · 找一位懂这座城的人')
}

function setRole(role) {
  if (!userStore.loggedIn) {
    goLogin()
    return
  }
  switchRole(role)
  toast(role === 'guide' ? '已切换为地陪视角' : '已切换为游客视角')
}

async function handleLogout() {
  const ok = await confirm('退出后需要重新登录才能查看订单与钱包。', '退出登录')
  if (!ok) return
  await logout()
  toast('已退出登录')
}
</script>

<style lang="scss" scoped>
.page {
  padding-bottom: 40rpx;
}

.head {
  padding: calc(var(--status-bar-height) + 26rpx) 32rpx 30rpx;
  background: linear-gradient(170deg, var(--brand-soft, #fdeee8) 0%, rgba(247, 243, 237, 0) 100%);

  &__top {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  &__eyebrow {
    font-size: 18rpx;
    letter-spacing: 4rpx;
    color: $color-faint;
  }

  &__actions {
    display: flex;
    align-items: center;
    gap: 14rpx;
  }
}

.icon-btn {
  position: relative;
  width: 64rpx;
  height: 64rpx;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.72);
  border: 1rpx solid rgba(255, 255, 255, 0.9);
  display: flex;
  align-items: center;
  justify-content: center;

  &__dot {
    position: absolute;
    top: 12rpx;
    right: 14rpx;
    width: 12rpx;
    height: 12rpx;
    border-radius: 50%;
    background: var(--brand-primary);
    border: 2rpx solid #fff;
  }
}

.profile {
  display: flex;
  align-items: center;
  gap: 22rpx;
  margin-top: 34rpx;

  &__body {
    flex: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 6rpx;
  }

  &__row {
    display: flex;
    align-items: center;
    gap: 10rpx;
    flex-wrap: wrap;
  }

  &__name {
    font-size: 40rpx;
    font-weight: 800;
    letter-spacing: 0.5rpx;
    color: $color-ink;
  }

  &__meta {
    font-size: 22rpx;
    color: $color-muted;
    letter-spacing: 0.5rpx;
  }

  &__bio {
    font-size: 20rpx;
    color: $color-faint;
  }

  &__edit {
    width: 60rpx;
    height: 60rpx;
    border-radius: 50%;
    background: rgba(255, 255, 255, 0.8);
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }
}

.body {
  padding: 0 32rpx;
  display: flex;
  flex-direction: column;
  gap: 22rpx;
}

.stats {
  display: flex;
  align-items: center;
  padding: 26rpx 8rpx;
  border-radius: $radius-lg;
  background: $color-surface;
  box-shadow: $shadow-card;
  margin-top: -8rpx;
}

.stat {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6rpx;
  position: relative;

  &::after {
    content: '';
    position: absolute;
    right: 0;
    top: 10rpx;
    bottom: 10rpx;
    width: 1rpx;
    background: $color-line;
  }

  &:last-child::after {
    display: none;
  }

  &__value {
    font-size: 34rpx;
    font-weight: 800;
    color: $color-ink;
    letter-spacing: -0.5rpx;
  }

  &__label {
    font-size: 20rpx;
    color: $color-muted;
  }
}

.card {
  padding: 26rpx;
  border-radius: $radius-lg;
  background: $color-surface;
  box-shadow: $shadow-card;

  &--list {
    padding: 4rpx 26rpx;
  }

  &__head {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    margin-bottom: 18rpx;
  }

  &__title {
    font-size: 28rpx;
    font-weight: 700;
    color: $color-ink;
  }

  &__hint {
    font-size: 20rpx;
    color: $color-faint;
  }
}

.grid {
  display: flex;
  gap: 12rpx;

  &__item {
    flex: 1;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 10rpx;
    padding: 20rpx 0;
    border-radius: $radius-md;
    background: $color-surface-alt;

    &:active {
      opacity: 0.75;
    }
  }

  &__icon {
    width: 64rpx;
    height: 64rpx;
    border-radius: 50%;
    background: #fff;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 6rpx 18rpx rgba(72, 52, 34, 0.05);
  }

  &__label {
    font-size: 21rpx;
    color: $color-ink-2;
  }
}

.banner {
  position: relative;
  display: flex;
  align-items: center;
  padding: 30rpx;
  border-radius: $radius-lg;
  overflow: hidden;
  background: linear-gradient(125deg, #2b2520 0%, #4a3b2f 55%, var(--brand-deep, #c64a2a) 130%);
  box-shadow: 0 18rpx 40rpx rgba(43, 37, 32, 0.22);

  &::after {
    content: '';
    position: absolute;
    right: -70rpx;
    bottom: -90rpx;
    width: 260rpx;
    height: 260rpx;
    border-radius: 50%;
    border: 1rpx solid rgba(255, 255, 255, 0.14);
  }

  &__body {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 6rpx;
    position: relative;
    z-index: 1;
  }

  &__eyebrow {
    font-size: 16rpx;
    letter-spacing: 3rpx;
    color: rgba(255, 255, 255, 0.5);
  }

  &__title {
    font-size: 34rpx;
    font-weight: 800;
    letter-spacing: 1rpx;
    color: #fff;
  }

  &__desc {
    font-size: 21rpx;
    color: rgba(255, 255, 255, 0.72);
  }

  &__status {
    display: flex;
    align-items: center;
    gap: 8rpx;
    margin-top: 10rpx;
    font-size: 19rpx;
    color: rgba(255, 255, 255, 0.86);
  }

  &__dot {
    width: 10rpx;
    height: 10rpx;
    border-radius: 50%;
    flex-shrink: 0;
  }

  &__arrow {
    width: 64rpx;
    height: 64rpx;
    border-radius: 50%;
    background: rgba(255, 255, 255, 0.16);
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    position: relative;
    z-index: 1;
  }
}

.skins {
  display: flex;
  gap: 14rpx;
}

.skin {
  flex: 1;
  padding: 16rpx;
  border-radius: $radius-md;
  border: 2rpx solid transparent;
  background: $color-surface-alt;

  &.is-active {
    border-color: var(--brand-primary);
    background: var(--brand-soft, #fdeee8);
  }

  &__swatch {
    height: 64rpx;
    border-radius: $radius-sm;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: inset 0 0 0 1rpx rgba(255, 255, 255, 0.2);
  }

  &__name {
    display: block;
    margin-top: 10rpx;
    font-size: 22rpx;
    font-weight: 600;
    color: $color-ink;
  }

  &__desc {
    display: block;
    margin-top: 2rpx;
    font-size: 17rpx;
    line-height: 1.4;
    color: $color-faint;
  }
}

.role-demo {
  padding: 22rpx;
  border-radius: $radius-lg;
  border: 1rpx dashed $color-line-strong;

  &__label {
    display: block;
    font-size: 20rpx;
    color: $color-faint;
    text-align: center;
    margin-bottom: 14rpx;
  }

  &__seg {
    display: flex;
    gap: 8rpx;
    padding: 6rpx;
    border-radius: $radius-pill;
    background: $color-surface-alt;

    view {
      flex: 1;
      height: 58rpx;
      border-radius: $radius-pill;
      font-size: 23rpx;
      color: $color-muted;
      text-align: center;
      line-height: 58rpx;

      &.is-active {
        background: $color-surface;
        color: var(--brand-primary);
        font-weight: 600;
        box-shadow: 0 6rpx 18rpx rgba(72, 52, 34, 0.07);
      }
    }
  }
}

.version {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6rpx;
  padding: 20rpx 0 10rpx;
  font-size: 19rpx;
  letter-spacing: 1rpx;
  color: $color-faint;

  &__sub {
    font-size: 17rpx;
    letter-spacing: 2rpx;
    color: #cfc7bc;
  }
}
</style>
