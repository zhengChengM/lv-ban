<template>
  <view class="page" :style="themeVars">
    <block v-if="order">
      <view class="hero" :style="{ background: heroBg }">
        <view class="hero__top">
          <view class="hero__badge">
            <lb-icon :name="meta.icon" :size="24" color="#FFFFFF" />
            <text>{{ meta.label }}</text>
          </view>
          <text class="hero__no" @tap="copyNo">订单号 {{ order.id }}</text>
        </view>
        <text class="hero__title">{{ meta.label }}</text>
        <text class="hero__desc">{{ meta.desc }}</text>
        <view v-if="order.status === 0" class="hero__expire">
          <lb-icon name="clock" :size="22" color="#FFFFFF" />
          <text>请在 15 分钟内完成支付，超时自动取消</text>
        </view>
      </view>

      <view class="card">
        <view class="card__head">
          <text class="card__title">行程状态</text>
          <text class="card__extra">{{ order.timeline.length }} 条记录</text>
        </view>
        <view class="timeline">
          <view
            v-for="(item, index) in order.timeline"
            :key="index"
            class="timeline__item"
            :class="{ 'is-last': index === order.timeline.length - 1 }"
          >
            <view class="timeline__rail">
              <view class="timeline__dot" :class="{ 'is-active': index === order.timeline.length - 1 }" />
            </view>
            <view class="timeline__body">
              <view class="timeline__row">
                <text class="timeline__label">{{ item.label }}</text>
                <text class="timeline__time">{{ item.time.slice(5) }}</text>
              </view>
              <text class="timeline__operator">{{ item.operator }}</text>
            </view>
          </view>
        </view>
      </view>

      <view class="card">
        <view class="card__head">
          <text class="card__title">服务信息</text>
          <text class="card__extra">{{ order.people }} 人 · {{ order.date }}</text>
        </view>
        <view class="goods">
          <image class="goods__cover" :src="order.cover" mode="aspectFill" />
          <view class="goods__body">
            <text class="goods__title">{{ order.title }}</text>
            <view class="goods__row">
              <lb-icon name="calendar" :size="22" color="#8C847A" />
              <text>{{ order.date }} · {{ weekdayLabel(order.date) }}</text>
            </view>
            <view class="goods__price">
              <text class="currency">¥</text>
              <text class="num">{{ formatPrice(order.price) }}</text>
            </view>
          </view>
        </view>

        <view v-if="order.note" class="note">
          <text class="note__label">游客备注</text>
          <text class="note__text">{{ order.note }}</text>
        </view>

        <view class="address">
          <view class="address__icon">
            <lb-icon name="location" :size="28" color="var(--brand-primary)" />
          </view>
          <view class="address__body">
            <text class="address__label">服务地点</text>
            <text class="address__text">{{ order.address }}</text>
          </view>
          <lb-button variant="soft" size="sm" @tap="openMap">导航</lb-button>
        </view>
      </view>

      <view class="card">
        <view class="card__head">
          <text class="card__title">服务双方</text>
          <text v-if="!revealed" class="card__extra card__extra--action" @tap="askReveal">
            {{ [1, 2, 3, 4].includes(order.status) ? '授权查看真实号码' : '支付后可查看号码' }}
          </text>
        </view>

        <view class="person">
          <lb-avatar :src="order.guide.avatar" :name="order.guide.name" :size="76" />
          <view class="person__body">
            <view class="person__row">
              <text class="person__name">{{ order.guide.name }}</text>
              <lb-tag type="soft" size="sm">认证地陪</lb-tag>
            </view>
            <text class="person__phone">{{ revealed ? order.guide.phone : maskPhone(order.guide.phone) }}</text>
          </view>
          <view class="person__call" :class="{ 'is-disabled': !revealed }" @tap="call(order.guide.phone)">
            <lb-icon name="phone" :size="28" :color="revealed ? '#2F9E6B' : '#B7AFA4'" />
          </view>
        </view>

        <view class="person">
          <lb-avatar :src="order.tourist.avatar" :name="order.tourist.name" :size="76" />
          <view class="person__body">
            <view class="person__row">
              <text class="person__name">{{ order.tourist.name }}</text>
              <lb-tag type="outline" size="sm">游客</lb-tag>
            </view>
            <text class="person__phone">{{ revealed ? order.tourist.phone : maskPhone(order.tourist.phone) }}</text>
          </view>
          <view class="person__call" :class="{ 'is-disabled': !revealed }" @tap="call(order.tourist.phone)">
            <lb-icon name="phone" :size="28" :color="revealed ? '#2F9E6B' : '#B7AFA4'" />
          </view>
        </view>

        <view class="privacy">
          <lb-icon name="lock" :size="22" color="#8C847A" />
          <text>号码仅用于本次服务沟通，平台全程加密存储</text>
        </view>
      </view>

      <view class="card">
        <view class="card__head">
          <text class="card__title">安全与帮助</text>
        </view>
        <view class="help">
          <view class="help__item help__item--danger" @tap="sos">
            <view class="help__icon">
              <lb-icon name="alert" :size="30" color="#D6453D" />
            </view>
            <view class="help__body">
              <text class="help__title">一键报警</text>
              <text class="help__desc">遇到紧急情况，直接拨打 110</text>
            </view>
            <lb-icon name="chevron-right" :size="24" color="#C9C1B6" />
          </view>
          <view class="help__item" @tap="openMap">
            <view class="help__icon">
              <lb-icon name="navigation" :size="30" color="var(--brand-primary)" />
            </view>
            <view class="help__body">
              <text class="help__title">导航到服务地点</text>
              <text class="help__desc">唤起手机地图，规划路线</text>
            </view>
            <lb-icon name="chevron-right" :size="24" color="#C9C1B6" />
          </view>
          <view class="help__item" @tap="contactService">
            <view class="help__icon">
              <lb-icon name="message" :size="30" color="var(--brand-primary)" />
            </view>
            <view class="help__body">
              <text class="help__title">联系旅伴客服</text>
              <text class="help__desc">行程问题、退款与投诉处理</text>
            </view>
            <lb-icon name="chevron-right" :size="24" color="#C9C1B6" />
          </view>
        </view>
      </view>

      <view v-if="order.refund" class="refund-card">
        <view class="refund-card__head">
          <text class="refund-card__title">退款进度</text>
          <lb-tag type="soft" size="sm">
            {{ order.refund.status === 'success' ? '已退款' : order.refund.status === 'failed' ? '退款失败' : '处理中' }}
          </lb-tag>
        </view>
        <view class="refund-card__row">
          <text>退款金额</text>
          <text class="refund-card__amount">¥{{ formatPrice(order.refund.amount) }}</text>
        </view>
        <view class="refund-card__row">
          <text>发起时间</text>
          <text>{{ order.refund.createdAt }}</text>
        </view>
        <view v-if="order.refund.tradeNo" class="refund-card__row">
          <text>渠道凭证</text>
          <text class="refund-card__no">{{ order.refund.tradeNo }}</text>
        </view>
      </view>

      <view class="bottom-space" />

      <view class="footer">
        <view class="footer__meta">
          <text class="footer__label">订单金额</text>
          <text class="footer__value">¥{{ formatPrice(order.price) }}</text>
          <text v-if="order.discount" class="footer__cut">已优惠 ¥{{ formatPrice(order.discount) }}</text>
        </view>
        <view class="footer__actions">
          <picker
            v-if="order.status === 1 && !isGuide"
            mode="date"
            :value="order.date"
            :start="minDate"
            @change="onReschedule"
          >
            <lb-button variant="soft" size="md">改期</lb-button>
          </picker>
          <lb-button
            v-if="isGuide && order.status === 1 && !order.accepted"
            variant="primary"
            size="md"
            @tap="acceptOrder"
          >
            接单
          </lb-button>
          <lb-button
            v-for="action in actions"
            :key="action.type"
            :variant="action.variant"
            size="md"
            :disabled="action.type === 'none'"
            @tap="handleAction(action)"
          >
            {{ action.label }}
          </lb-button>
        </view>
      </view>
    </block>

    <lb-empty
      v-else
      icon="receipt"
      title="订单不存在"
      desc="订单可能已被删除，请返回列表查看"
      action="返回订单"
      @action="back"
    />
  </view>
</template>

<script setup>
import { computed, ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { themeVars } from '@/store/app'
import { findOrder, loadOrder, payOrder, cancelOrder, startService, finishService } from '@/store/order'
import { isGuide } from '@/store/user'
import { formatPrice, maskPhone, offsetDate, statusMeta, weekdayLabel, toast, confirm } from '@/utils/format'
import { post, get } from '@/utils/request'

const minDate = offsetDate(1)

const orderId = ref('')
const revealed = ref(false)

onLoad(async (options) => {
  orderId.value = options.id || ''
  if (!orderId.value) return
  try {
    await loadOrder(orderId.value)
  } catch (err) {
    toast(err.message)
  }
  if (options.paid === '1') {
    setTimeout(() => toast('支付成功，订单已生效'), 300)
  }
})

const order = computed(() => findOrder(orderId.value))
const meta = computed(() => statusMeta(order.value ? order.value.status : 5))

const heroBg = computed(() => {
  if (!order.value) return 'linear-gradient(135deg, #8C847A, #5E5850)'
  if ([4, 5].includes(order.value.status)) return 'linear-gradient(135deg, #9A9187 0%, #615B53 100%)'
  if (order.value.status === 0) return 'linear-gradient(135deg, #EDB35C 0%, #D99A2B 60%, #B87E1E 100%)'
  if (order.value.status === 2) return 'linear-gradient(135deg, #4FB58B 0%, #2F9E6B 60%, #1E7E53 100%)'
  return 'var(--brand-gradient, linear-gradient(135deg, #f89b70, #e8603c))'
})

async function acceptOrder() {
  try {
    await post(`/api/orders/${order.value.id}/accept`)
    toast('已接单，记得按时提供服务')
    await loadOrder(order.value.id)
  } catch (error) {
    toast(error.message)
  }
}

async function onReschedule(event) {
  const date = event.detail.value
  if (!date || date === order.value.date) return
  try {
    await post(`/api/orders/${order.value.id}/reschedule`, { date })
    toast('改期成功')
    await loadOrder(order.value.id)
  } catch (error) {
    toast(error.message)
  }
}

const actions = computed(() => {
  if (!order.value) return []
  const status = order.value.status
  const guide = isGuide.value
  const list = []
  if (status === 0) {
    if (!guide) {
      list.push({ label: '取消订单', type: 'cancel', variant: 'ghost' })
      list.push({ label: '去支付', type: 'pay', variant: 'primary' })
    }
  } else if (status === 1) {
    list.push({ label: guide ? '联系游客' : '联系地陪', type: 'call', variant: 'ghost' })
    if (guide) list.push({ label: '开始服务', type: 'start', variant: 'primary' })
  } else if (status === 2) {
    list.push({ label: '联系对方', type: 'call', variant: 'ghost' })
    if (guide) list.push({ label: '结束服务', type: 'finish', variant: 'primary' })
  } else if (status === 3) {
    list.push(guide ? { label: '等待游客评价', type: 'none', variant: 'ghost' } : { label: '去评价', type: 'rate', variant: 'primary' })
  } else {
    list.push({ label: '再次预约', type: 'again', variant: 'primary' })
  }
  return list
})

function copyNo() {
  uni.setClipboardData({
    data: order.value.id,
    success: () => toast('订单号已复制')
  })
}

function askReveal() {
  const status = order.value ? order.value.status : 5
  if (![1, 2, 3, 4].includes(status)) {
    toast('支付成功后即可查看')
    return
  }
  uni.showModal({
    title: '隐私授权',
    content: '为方便本次服务沟通，你将查看双方的脱敏号码。号码仅限本次行程使用，请勿外传。',
    confirmText: '同意并查看',
    confirmColor: '#E8603C',
    success: (res) => {
      if (res.confirm) {
        revealed.value = true
        toast('已授权查看真实号码')
      }
    }
  })
}

function call(phone) {
  if (!revealed.value) {
    askReveal()
    return
  }
  uni.makePhoneCall({
    phoneNumber: phone,
    fail: () => toast('当前环境不支持拨号')
  })
}

function openMap() {
  uni.openLocation({
    latitude: 30.657,
    longitude: 104.083,
    name: order.value.address,
    address: order.value.address,
    fail: () => toast('当前环境不支持打开地图')
  })
}

async function sos() {
  const ok = await confirm('将立即拨打 110 报警电话，请确认当前情况紧急。', '一键报警')
  if (!ok) return
  uni.makePhoneCall({
    phoneNumber: '110',
    fail: () => toast('请手动拨打 110')
  })
}

async function contactService() {
  let phone = '400-820-1234'
  try {
    const data = await get('/api/settings/public')
    if (data?.servicePhone) phone = data.servicePhone
  } catch (error) {
    /* 使用默认号码 */
  }
  uni.showModal({
    title: '联系旅伴客服',
    content: `客服电话：${phone}\n点击「复制号码」后可直接拨打。`,
    confirmText: '复制号码',
    confirmColor: '#E8603C',
    success: (res) => {
      if (res.confirm) uni.setClipboardData({ data: phone })
    }
  })
}

async function handleAction(action) {
  if (!order.value) return
  if (action.type === 'pay') {
    const ok = await confirm(`确认使用微信支付 ¥${formatPrice(order.value.price)}？`, '确认支付')
    if (!ok) return
    uni.showLoading({ title: '支付中…', mask: true })
    try {
      await payOrder(order.value.id)
      uni.hideLoading()
      toast('支付成功')
    } catch (err) {
      uni.hideLoading()
      toast(err.message)
    }
  } else if (action.type === 'cancel') {
    const ok = await confirm('取消后订单将关闭，已支付金额按规则原路退回。', '取消订单')
    if (!ok) return
    try {
      await cancelOrder(order.value.id, '游客取消')
      toast('订单已取消')
    } catch (err) {
      toast(err.message)
    }
  } else if (action.type === 'start') {
    const ok = await confirm('确认已到达服务地点并开始服务？', '开始服务')
    if (!ok) return
    try {
      await startService(order.value.id)
      toast('已开始服务')
    } catch (err) {
      toast(err.message)
    }
  } else if (action.type === 'finish') {
    const ok = await confirm('确认结束本次服务？', '结束服务')
    if (!ok) return
    try {
      await finishService(order.value.id)
      toast('服务已结束，等待游客评价')
    } catch (err) {
      toast(err.message)
    }
  } else if (action.type === 'rate') {
    uni.navigateTo({ url: `/pages/order/rate?id=${order.value.id}` })
  } else if (action.type === 'again') {
    uni.navigateTo({ url: `/pages/goods/detail?id=${order.value.goodsId}` })
  } else if (action.type === 'call') {
    const counterpart = isGuide.value ? order.value.tourist : order.value.guide
    call(counterpart.phone)
  }
}

function back() {
  uni.navigateBack()
}
</script>

<style lang="scss" scoped>
.page {
  padding: 24rpx 28rpx 0;
}

.hero {
  position: relative;
  padding: 28rpx;
  border-radius: $radius-lg;
  overflow: hidden;
  box-shadow: 0 18rpx 44rpx rgba(60, 42, 28, 0.18);

  &::after {
    content: '';
    position: absolute;
    right: -60rpx;
    top: -80rpx;
    width: 240rpx;
    height: 240rpx;
    border-radius: 50%;
    border: 1rpx solid rgba(255, 255, 255, 0.22);
  }

  &__top {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  &__badge {
    display: flex;
    align-items: center;
    gap: 6rpx;
    height: 44rpx;
    padding: 0 16rpx;
    border-radius: $radius-pill;
    background: rgba(255, 255, 255, 0.22);
    color: #fff;
    font-size: 21rpx;
  }

  &__no {
    font-size: 19rpx;
    color: rgba(255, 255, 255, 0.76);
    letter-spacing: 0.5rpx;
  }

  &__title {
    display: block;
    margin-top: 26rpx;
    font-size: 52rpx;
    font-weight: 800;
    letter-spacing: 2rpx;
    color: #fff;
    line-height: 1.2;
  }

  &__desc {
    display: block;
    margin-top: 8rpx;
    font-size: 24rpx;
    color: rgba(255, 255, 255, 0.86);
  }

  &__expire {
    display: flex;
    align-items: center;
    gap: 8rpx;
    margin-top: 22rpx;
    padding: 14rpx 18rpx;
    border-radius: $radius-md;
    background: rgba(255, 255, 255, 0.18);
    font-size: 21rpx;
    color: #fff;
  }
}

.card {
  margin-top: 22rpx;
  padding: 26rpx;
  border-radius: $radius-lg;
  background: $color-surface;
  box-shadow: $shadow-card;

  &__head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16rpx;
    margin-bottom: 20rpx;
  }

  &__title {
    font-size: 29rpx;
    font-weight: 700;
    color: $color-ink;
  }

  &__extra {
    font-size: 20rpx;
    color: $color-faint;

    &--action {
      color: var(--brand-primary);
      font-weight: 500;
    }
  }
}

.timeline {
  display: flex;
  flex-direction: column;

  &__item {
    display: flex;
    gap: 16rpx;
    min-height: 88rpx;
  }

  &__rail {
    position: relative;
    width: 20rpx;
    display: flex;
    justify-content: center;
  }

  &__dot {
    position: relative;
    z-index: 1;
    width: 14rpx;
    height: 14rpx;
    border-radius: 50%;
    background: $color-line-strong;
    margin-top: 8rpx;

    &.is-active {
      width: 18rpx;
      height: 18rpx;
      background: var(--brand-primary);
      box-shadow: 0 0 0 6rpx var(--brand-soft, #fdeee8);
    }
  }

  &__item:not(.is-last) &__rail::after {
    content: '';
    position: absolute;
    top: 22rpx;
    bottom: 0;
    width: 2rpx;
    background: $color-line;
  }

  &__body {
    flex: 1;
    min-width: 0;
    padding-bottom: 22rpx;
  }

  &__row {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    gap: 12rpx;
  }

  &__label {
    font-size: 25rpx;
    font-weight: 500;
    color: $color-ink;
  }

  &__time {
    font-size: 19rpx;
    color: $color-faint;
  }

  &__operator {
    display: block;
    margin-top: 4rpx;
    font-size: 21rpx;
    color: $color-muted;
  }
}

.goods {
  display: flex;
  gap: 18rpx;

  &__cover {
    width: 168rpx;
    height: 168rpx;
    border-radius: $radius-md;
    flex-shrink: 0;
  }

  &__body {
    flex: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 8rpx;
  }

  &__title {
    font-size: 27rpx;
    font-weight: 600;
    line-height: 1.45;
    color: $color-ink;
  }

  &__row {
    display: flex;
    align-items: center;
    gap: 6rpx;
    font-size: 21rpx;
    color: $color-muted;
  }

  &__price {
    margin-top: auto;
    display: flex;
    align-items: baseline;
    color: var(--brand-primary);
    font-weight: 700;

    .currency {
      font-size: 20rpx;
    }

    .num {
      font-size: 32rpx;
    }
  }
}

.note {
  margin-top: 20rpx;
  padding: 18rpx;
  border-radius: $radius-md;
  background: $color-surface-alt;

  &__label {
    display: block;
    font-size: 21rpx;
    color: $color-faint;
  }

  &__text {
    display: block;
    margin-top: 6rpx;
    font-size: 23rpx;
    line-height: 1.65;
    color: $color-ink-2;
  }
}

.address {
  display: flex;
  align-items: center;
  gap: 14rpx;
  margin-top: 20rpx;
  padding-top: 20rpx;
  border-top: 1rpx solid $color-line;

  &__icon {
    width: 56rpx;
    height: 56rpx;
    border-radius: 50%;
    background: var(--brand-soft, #fdeee8);
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }

  &__body {
    flex: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 4rpx;
  }

  &__label {
    font-size: 20rpx;
    color: $color-faint;
  }

  &__text {
    font-size: 24rpx;
    color: $color-ink;
    overflow: hidden;
    white-space: nowrap;
    text-overflow: ellipsis;
  }
}

.person {
  display: flex;
  align-items: center;
  gap: 16rpx;
  padding: 16rpx 0;

  &__body {
    flex: 1;
    min-width: 0;
  }

  &__row {
    display: flex;
    align-items: center;
    gap: 10rpx;
  }

  &__name {
    font-size: 26rpx;
    font-weight: 600;
    color: $color-ink;
  }

  &__phone {
    display: block;
    margin-top: 4rpx;
    font-size: 22rpx;
    color: $color-muted;
    letter-spacing: 0.5rpx;
  }

  &__call {
    width: 64rpx;
    height: 64rpx;
    border-radius: 50%;
    background: #eaf6f0;
    display: flex;
    align-items: center;
    justify-content: center;

    &.is-disabled {
      background: $color-surface-alt;
    }
  }
}

.privacy {
  display: flex;
  align-items: center;
  gap: 8rpx;
  margin-top: 12rpx;
  padding-top: 16rpx;
  border-top: 1rpx solid $color-line;
  font-size: 19rpx;
  color: $color-faint;
}

.help {
  display: flex;
  flex-direction: column;

  &__item {
    display: flex;
    align-items: center;
    gap: 16rpx;
    padding: 18rpx 0;
    border-bottom: 1rpx solid $color-line;

    &:last-child {
      border-bottom: none;
      padding-bottom: 4rpx;
    }
  }

  &__icon {
    width: 64rpx;
    height: 64rpx;
    border-radius: 20rpx;
    background: var(--brand-soft, #fdeee8);
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }

  &__item--danger &__icon {
    background: #fbeceb;
  }

  &__body {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 4rpx;
  }

  &__title {
    font-size: 26rpx;
    font-weight: 500;
    color: $color-ink;
  }

  &__item--danger &__title {
    color: $color-danger;
  }

  &__desc {
    font-size: 20rpx;
    color: $color-faint;
  }
}

.bottom-space {
  height: 180rpx;
}

.refund-card {
  margin: 0 32rpx 24rpx;
  padding: 26rpx;
  border-radius: $radius-lg;
  background: $color-surface;
  box-shadow: $shadow-card;

  &__head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 16rpx;
  }

  &__title {
    font-size: 26rpx;
    font-weight: 700;
    color: $color-ink;
  }

  &__row {
    display: flex;
    justify-content: space-between;
    padding: 8rpx 0;
    font-size: 22rpx;
    color: $color-muted;
  }

  &__amount {
    font-weight: 700;
    color: #d9534f;
  }

  &__no {
    font-size: 19rpx;
    color: $color-faint;
  }
}

.footer {
  position: fixed;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 60;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20rpx;
  padding: 16rpx 28rpx;
  background: rgba(255, 255, 255, 0.97);
  backdrop-filter: blur(18rpx);
  box-shadow: 0 -8rpx 30rpx rgba(72, 52, 34, 0.07);
  @include safe-bottom(16rpx);

  &__meta {
    display: flex;
    flex-direction: column;
    gap: 2rpx;
  }

  &__label {
    font-size: 19rpx;
    color: $color-faint;
  }

  &__value {
    font-size: 32rpx;
    font-weight: 800;
    color: var(--brand-primary);
  }

  &__cut {
    font-size: 18rpx;
    color: $color-success;
  }

  &__actions {
    display: flex;
    align-items: center;
    gap: 12rpx;
  }
}
</style>
