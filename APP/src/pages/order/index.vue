<template>
  <view class="page" :style="themeVars">
    <view class="head">
      <view class="head__top">
        <view class="head__titles">
          <text class="head__eyebrow">MY TRIPS · 行程记录</text>
          <text class="head__title">订单</text>
        </view>
        <view class="role-chip" @tap="switchView">
          <lb-icon :name="isGuide ? 'shield' : 'user'" :size="22" color="var(--brand-primary)" />
          <text>{{ isGuide ? '地陪视角' : '游客视角' }}</text>
          <lb-icon name="chevron-down" :size="18" color="var(--brand-primary)" />
        </view>
      </view>
      <text class="head__sub">每一次相遇，都值得被好好记录</text>

      <view class="tabs">
        <lb-segment v-model="active" :options="tabs" />
      </view>
    </view>

    <view v-if="!userStore.loggedIn" class="login-card">
      <view class="login-card__icon">
        <lb-icon name="lock" :size="40" color="var(--brand-primary)" />
      </view>
      <text class="login-card__title">登录后查看你的行程</text>
      <text class="login-card__desc">待支付、待服务、待评价的订单都会在这里</text>
      <lb-button size="md" @tap="goLogin">手机号登录</lb-button>
    </view>

    <view v-else class="list">
      <view v-for="order in orders" :key="order.id" class="order" @tap="goDetail(order.id)">
        <view class="order__head">
          <view class="order__no">
            <lb-icon name="receipt" :size="24" color="#B7AFA4" />
            <text>{{ order.id }}</text>
          </view>
          <text class="order__status" :style="{ color: metaOf(order).color, background: metaOf(order).bg }">
            {{ metaOf(order).label }}
          </text>
        </view>

        <view class="order__body">
          <image class="order__cover" :src="order.cover" mode="aspectFill" />
          <view class="order__info">
            <text class="order__title">{{ order.title }}</text>
            <view class="order__meta">
              <lb-icon name="calendar" :size="22" color="#B7AFA4" />
              <text>{{ order.date }} · {{ order.people }} 人</text>
            </view>
            <view class="order__meta">
              <lb-icon :name="isGuide ? 'user' : 'shield'" :size="22" color="#B7AFA4" />
              <text>{{ isGuide ? `游客 ${order.tourist.name}` : `地陪 ${order.guide.name}` }}</text>
            </view>
            <view class="order__amount">
              <text class="order__amount-label">合计</text>
              <text class="order__amount-value">¥{{ formatPrice(order.price) }}</text>
            </view>
          </view>
        </view>

        <view class="order__foot">
          <text class="order__time">{{ order.createdAt }} 下单</text>
          <view class="order__actions">
            <lb-button v-if="secondaryOf(order)" variant="ghost" size="sm" @tap.stop="handleSecondary(order)">
              {{ secondaryOf(order) }}
            </lb-button>
            <lb-button v-if="primaryOf(order)" size="sm" @tap.stop="handlePrimary(order)">
              {{ primaryOf(order).label }}
            </lb-button>
          </view>
        </view>
      </view>

      <lb-empty
        v-if="!orders.length"
        icon="receipt"
        title="这里还没有订单"
        :desc="active === 'all' ? '去发现本地的玩法，开启第一段旅程' : '其他状态的订单也可以切换查看'"
        action="去发现玩法"
        @action="goHome"
      />
      <view v-else class="list__end">— 共 {{ orders.length }} 笔订单 —</view>
    </view>
  </view>
</template>

<script setup>
import { computed, ref } from 'vue'
import { onPullDownRefresh, onShow } from '@dcloudio/uni-app'
import { appStore, themeVars } from '@/store/app'
import { orderStore, orderCounts, loadOrders, payOrder, cancelOrder, startService, finishService } from '@/store/order'
import { userStore, isGuide, switchRole } from '@/store/user'
import { formatPrice, statusMeta, toast, confirm } from '@/utils/format'

const active = ref('all')

const tabs = computed(() => [
  { label: '全部', value: 'all' },
  { label: '待支付', value: 0, badge: orderCounts.value[0] || '' },
  { label: '待服务', value: 1, badge: orderCounts.value[1] || '' },
  { label: '服务中', value: 2, badge: orderCounts.value[2] || '' },
  { label: '待评价', value: 3, badge: orderCounts.value[3] || '' },
  { label: '已完成', value: 4 }
])

const orders = computed(() => {
  const list = active.value === 'all' ? orderStore.list : orderStore.list.filter((item) => item.status === active.value)
  return [...list].sort((a, b) => String(b.createdAt).localeCompare(String(a.createdAt)))
})

onShow(() => {
  if (appStore.orderTab !== null && appStore.orderTab !== undefined) {
    active.value = appStore.orderTab
    appStore.orderTab = null
  }
  if (userStore.loggedIn) loadOrders().catch(() => {})
})

onPullDownRefresh(async () => {
  if (userStore.loggedIn) await loadOrders().catch(() => {})
  uni.stopPullDownRefresh()
  toast('订单已更新')
})

function metaOf(order) {
  return statusMeta(order.status)
}

function primaryOf(order) {
  if (order.status === 0 && !isGuide.value) return { label: '去支付', type: 'pay' }
  if (order.status === 1 && isGuide.value) return { label: '开始服务', type: 'start' }
  if (order.status === 2 && isGuide.value) return { label: '结束服务', type: 'finish' }
  if (order.status === 3 && !isGuide.value) return { label: '去评价', type: 'rate' }
  return null
}

function secondaryOf(order) {
  if (order.status === 0) return isGuide.value ? '' : '取消订单'
  if (order.status === 1 && !isGuide.value) return '联系地陪'
  if (order.status === 2) return '联系对方'
  if (order.status === 4) return '再次预约'
  return ''
}

async function handlePrimary(order) {
  const action = primaryOf(order)
  if (!action) return
  if (action.type === 'pay') {
    const ok = await confirm(`确认使用微信支付 ¥${formatPrice(order.price)}？`, '确认支付')
    if (!ok) return
    uni.showLoading({ title: '支付中…', mask: true })
    try {
      await payOrder(order.id)
      uni.hideLoading()
      toast('支付成功，等待地陪确认')
    } catch (err) {
      uni.hideLoading()
      toast(err.message)
    }
  } else if (action.type === 'start') {
    const ok = await confirm('确认已到达服务地点并开始服务？', '开始服务')
    if (!ok) return
    try {
      await startService(order.id)
      toast('已开始服务，行程计时中')
    } catch (err) {
      toast(err.message)
    }
  } else if (action.type === 'finish') {
    const ok = await confirm('确认结束本次服务？结束后将进入待评价', '结束服务')
    if (!ok) return
    try {
      await finishService(order.id)
      toast('服务已结束')
    } catch (err) {
      toast(err.message)
    }
  } else if (action.type === 'rate') {
    uni.navigateTo({ url: `/pages/order/rate?id=${order.id}` })
  }
}

async function handleSecondary(order) {
  if (order.status === 0) {
    const ok = await confirm('取消后订单将关闭，优惠与价格不再保留。', '取消订单')
    if (!ok) return
    try {
      await cancelOrder(order.id, '游客取消')
      toast('订单已取消')
    } catch (err) {
      toast(err.message)
    }
  } else if (order.status === 4) {
    uni.navigateTo({ url: `/pages/goods/detail?id=${order.goodsId}` })
  } else {
    goDetail(order.id)
  }
}

function switchView() {
  uni.showActionSheet({
    itemList: ['游客视角', '地陪视角'],
    success: (res) => {
      switchRole(res.tapIndex === 0 ? 'tourist' : 'guide')
      toast(res.tapIndex === 0 ? '已切换为游客视角' : '已切换为地陪视角')
    }
  })
}

function goDetail(id) {
  uni.navigateTo({ url: `/pages/order/detail?id=${id}` })
}

function goLogin() {
  uni.navigateTo({ url: '/pages/login/index' })
}

function goHome() {
  uni.switchTab({ url: '/pages/index/index' })
}
</script>

<style lang="scss" scoped>
.page {
  padding-bottom: 30rpx;
}

.head {
  padding: calc(var(--status-bar-height) + 26rpx) 32rpx 0;
  background: radial-gradient(circle at 92% -20%, var(--brand-soft, #fdeee8) 0%, rgba(255, 255, 255, 0) 60%),
    $color-bg;

  &__top {
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
  }

  &__titles {
    display: flex;
    flex-direction: column;
    gap: 8rpx;
  }

  &__eyebrow {
    font-size: 18rpx;
    letter-spacing: 3rpx;
    color: $color-faint;
  }

  &__title {
    font-size: 58rpx;
    font-weight: 800;
    letter-spacing: 2rpx;
    color: $color-ink;
    line-height: 1.1;
  }

  &__sub {
    display: block;
    margin-top: 14rpx;
    font-size: 23rpx;
    color: $color-muted;
  }
}

.role-chip {
  display: flex;
  align-items: center;
  gap: 5rpx;
  height: 60rpx;
  padding: 0 20rpx;
  border-radius: $radius-pill;
  background: var(--brand-soft, #fdeee8);
  color: var(--brand-primary);
  font-size: 21rpx;
  font-weight: 500;
}

.tabs {
  margin-top: 28rpx;
  padding-bottom: 6rpx;
}

.login-card {
  margin: 40rpx 32rpx 0;
  padding: 48rpx 36rpx;
  border-radius: $radius-lg;
  background: $color-surface;
  box-shadow: $shadow-card;
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;

  &__icon {
    width: 116rpx;
    height: 116rpx;
    border-radius: 50%;
    background: var(--brand-soft, #fdeee8);
    display: flex;
    align-items: center;
    justify-content: center;
    margin-bottom: 24rpx;
  }

  &__title {
    font-size: 30rpx;
    font-weight: 700;
    color: $color-ink;
  }

  &__desc {
    margin: 10rpx 0 28rpx;
    font-size: 22rpx;
    color: $color-faint;
  }
}

.list {
  display: flex;
  flex-direction: column;
  gap: 22rpx;
  padding: 26rpx 32rpx 0;

  &__end {
    padding: 24rpx 0 10rpx;
    text-align: center;
    font-size: 20rpx;
    color: $color-faint;
  }
}

.order {
  padding: 24rpx;
  border-radius: $radius-lg;
  background: $color-surface;
  box-shadow: $shadow-card;

  &__head {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  &__no {
    display: flex;
    align-items: center;
    gap: 6rpx;
    font-size: 20rpx;
    color: $color-faint;
    letter-spacing: 0.5rpx;
  }

  &__status {
    height: 40rpx;
    padding: 0 16rpx;
    border-radius: $radius-pill;
    font-size: 21rpx;
    line-height: 40rpx;
    font-weight: 600;
  }

  &__body {
    display: flex;
    gap: 18rpx;
    margin-top: 18rpx;
  }

  &__cover {
    width: 176rpx;
    height: 176rpx;
    border-radius: $radius-md;
    flex-shrink: 0;
  }

  &__info {
    flex: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 8rpx;
  }

  &__title {
    font-size: 28rpx;
    font-weight: 600;
    line-height: 1.4;
    color: $color-ink;
    overflow: hidden;
    text-overflow: ellipsis;
    display: -webkit-box;
    -webkit-box-orient: vertical;
    -webkit-line-clamp: 2;
  }

  &__meta {
    display: flex;
    align-items: center;
    gap: 6rpx;
    font-size: 21rpx;
    color: $color-muted;
  }

  &__amount {
    margin-top: auto;
    display: flex;
    align-items: baseline;
    gap: 6rpx;
  }

  &__amount-label {
    font-size: 20rpx;
    color: $color-faint;
  }

  &__amount-value {
    font-size: 30rpx;
    font-weight: 800;
    color: var(--brand-primary);
  }

  &__foot {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16rpx;
    margin-top: 20rpx;
    padding-top: 18rpx;
    border-top: 1rpx solid $color-line;
  }

  &__time {
    font-size: 19rpx;
    color: $color-faint;
  }

  &__actions {
    display: flex;
    align-items: center;
    gap: 12rpx;
  }
}
</style>
