<template>
  <view class="page" :style="themeVars">
    <view class="card">
      <view class="card__title">预约信息</view>
      <view class="goods">
        <image class="goods__cover" :src="goods.cover" mode="aspectFill" />
        <view class="goods__body">
          <text class="goods__title">{{ goods.title }}</text>
          <text class="goods__meta">{{ goods.type }} · {{ goods.duration }}</text>
          <view class="goods__price">
            <text class="currency">¥</text>
            <text class="num">{{ goods.price }}</text>
            <text class="unit">{{ goods.unit }}</text>
          </view>
        </view>
      </view>

      <view class="rows">
        <view class="row">
          <text class="row__label">服务日期</text>
          <text class="row__value">{{ date }} · {{ weekdayLabel(date) }}</text>
        </view>
        <view class="row">
          <text class="row__label">出行人数</text>
          <text class="row__value">{{ people }} 人</text>
        </view>
        <view class="row">
          <text class="row__label">服务地陪</text>
          <text class="row__value">{{ guide.name }} · {{ guide.rating }} 分</text>
        </view>
        <view class="row">
          <text class="row__label">联系电话</text>
          <text class="row__value">{{ maskPhone(profile.phone) }}</text>
        </view>
        <view v-if="note" class="row row--column">
          <text class="row__label">需求备注</text>
          <text class="row__note">{{ note }}</text>
        </view>
      </view>
    </view>

    <view class="card">
      <view class="card__title">费用明细</view>
      <view class="rows">
        <view class="row">
          <text class="row__label">服务费用</text>
          <text class="row__value">¥{{ formatPrice(goods.price) }}{{ goods.unit === '/ 人' ? ` × ${people}` : '' }}</text>
        </view>
        <view class="row">
          <text class="row__label">平台保障费</text>
          <text class="row__value row__value--success">¥0</text>
        </view>
        <view class="row" :class="{ 'row--tap': coupons.length }" @tap="togglePanel">
          <text class="row__label">优惠券</text>
          <view class="row__value row__value--pick">
            <text v-if="discount > 0" class="row__cut">-¥{{ formatPrice(discount) }}</text>
            <text v-else class="row__hint">{{ coupons.length ? `${coupons.length} 张可用` : '暂无可用优惠' }}</text>
            <lb-icon
              v-if="coupons.length"
              :name="panel ? 'chevron-down' : 'arrow-right'"
              :size="22"
              color="#B7AFA4"
            />
          </view>
        </view>
      </view>

      <view v-if="panel" class="coupons">
        <view class="coupon" :class="{ 'is-active': !couponId }" @tap="pick('')">
          <text class="coupon__name">不使用优惠券</text>
          <lb-icon v-if="!couponId" name="check" :size="24" color="var(--brand-primary)" />
        </view>
        <view
          v-for="item in coupons"
          :key="item.id"
          class="coupon"
          :class="{ 'is-active': couponId === item.id }"
          @tap="pick(item.id)"
        >
          <view class="coupon__body">
            <text class="coupon__name">{{ item.name }}</text>
            <text class="coupon__meta">满 {{ item.minAmount }} 元可用 · 抵扣 ¥{{ formatPrice(item.discount) }}</text>
          </view>
          <lb-icon v-if="couponId === item.id" name="check" :size="24" color="var(--brand-primary)" />
        </view>
      </view>

      <view class="total">
        <text class="total__label">应付合计</text>
        <view class="total__value">
          <text class="currency">¥</text>
          <text>{{ formatPrice(total) }}</text>
        </view>
      </view>
    </view>

    <view class="card">
      <view class="card__title">支付方式</view>
      <view
        v-for="item in channels"
        :key="item.value"
        class="channel"
        :class="{ 'is-active': channel === item.value }"
        @tap="channel = item.value"
      >
        <view class="channel__icon" :style="{ background: item.soft, color: item.color }">
          <lb-icon :name="item.icon" :size="32" :color="item.color" />
        </view>
        <view class="channel__body">
          <text class="channel__name">{{ item.label }}</text>
          <text class="channel__desc">{{ item.desc }}</text>
        </view>
        <view class="radio" :class="{ 'is-checked': channel === item.value }">
          <view class="radio__dot" />
        </view>
      </view>
    </view>

    <view class="card card--soft">
      <view class="policy">
        <lb-icon name="shield" :size="30" color="#2F9E6B" />
        <view class="policy__body">
          <text class="policy__title">平台担保交易</text>
          <text class="policy__desc">支付成功后订单生效，服务开始前 24 小时可免费取消；如与描述不符，可申请平台介入。</text>
        </view>
      </view>
    </view>

    <view class="bottom-space" />

    <view class="footer">
      <view class="footer__price">
        <text class="footer__label">合计</text>
        <text class="footer__value">¥{{ formatPrice(total) }}</text>
      </view>
      <lb-button size="lg" :loading="submitting" @tap="submit">提交订单</lb-button>
    </view>
  </view>
</template>

<script setup>
import { computed, ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { themeVars } from '@/store/app'
import { findGoods, loadGoodsDetail } from '@/store/goods'
import { profile, userStore } from '@/store/user'
import { createOrder, payOrder } from '@/store/order'
import { findGuide } from '@/store/catalog'
import { get } from '@/utils/request'
import { formatPrice, maskPhone, weekdayLabel } from '@/utils/format'

const goodsId = ref('')
const date = ref('')
const people = ref(2)
const note = ref('')
const channel = ref('wechat')
const submitting = ref(false)
const coupons = ref([])
const couponId = ref('')
const panel = ref(false)

const channels = [
  { value: 'wechat', label: '微信支付', desc: '推荐使用，安全快捷', icon: 'message', color: '#2F9E6B', soft: '#EAF6F0' },
  { value: 'alipay', label: '支付宝', desc: '支持花呗分期', icon: 'wallet', color: '#2B7BC4', soft: '#EAF2FA' }
]

onLoad(async (options) => {
  goodsId.value = options.id || ''
  date.value = options.date || ''
  people.value = Number(options.people) || 2
  note.value = decodeURIComponent(options.note || '')
  if (!goodsId.value) return
  try {
    await loadGoodsDetail(goodsId.value)
    await loadCoupons()
  } catch (err) {
    uni.showToast({ title: err.message, icon: 'none' })
  }
})

const emptyGoods = {
  id: '',
  guideId: '',
  title: '',
  type: '',
  duration: '',
  price: 0,
  unit: '',
  serviceArea: ''
}

const goods = computed(() => findGoods(goodsId.value) || emptyGoods)
const guide = computed(() => findGuide(goods.value.guideId))
const origin = computed(() => (goods.value.unit === '/ 人' ? goods.value.price * people.value : goods.value.price))
const selectedCoupon = computed(() => coupons.value.find((item) => item.id === couponId.value) || null)
const discount = computed(() => (selectedCoupon.value ? selectedCoupon.value.discount : 0))
const total = computed(() => Math.max(origin.value - discount.value, 0))

async function loadCoupons() {
  if (!userStore.loggedIn) return
  try {
    const data = await get('/api/coupons/usable', { amount: origin.value })
    coupons.value = Array.isArray(data) ? data : []
  } catch (err) {
    coupons.value = []
  }
}

function togglePanel() {
  if (!coupons.value.length) return
  panel.value = !panel.value
}

function pick(id) {
  couponId.value = id
  panel.value = false
}

async function submit() {
  if (!userStore.loggedIn) {
    uni.navigateTo({ url: '/pages/login/index' })
    return
  }
  if (submitting.value || !goods.value.id) return
  submitting.value = true
  uni.showLoading({ title: '正在创建订单…', mask: true })
  try {
    const order = await createOrder({
      goodsId: goods.value.id,
      date: date.value,
      people: people.value,
      note: note.value,
      address: goods.value.serviceArea,
      couponId: couponId.value
    })
    uni.hideLoading()
    uni.showLoading({ title: '正在调起支付…', mask: true })
    await payOrder(order.id, channel.value === 'wechat' ? '微信支付' : '支付宝')
    uni.hideLoading()
    uni.redirectTo({ url: `/pages/order/detail?id=${order.id}&paid=1` })
  } catch (err) {
    uni.hideLoading()
    uni.showToast({ title: err.message, icon: 'none' })
  } finally {
    submitting.value = false
  }
}
</script>

<style lang="scss" scoped>
.page {
  padding: 24rpx 32rpx 0;
}

.card {
  margin-bottom: 22rpx;
  padding: 28rpx;
  border-radius: $radius-lg;
  background: $color-surface;
  box-shadow: $shadow-card;

  &__title {
    font-size: 28rpx;
    font-weight: 700;
    color: $color-ink;
    margin-bottom: 18rpx;
  }

  &--soft {
    background: #f1f8f4;
    box-shadow: none;
    border: 1rpx solid #e0efe6;
  }
}

.goods {
  display: flex;
  gap: 18rpx;
  padding-bottom: 20rpx;
  border-bottom: 1rpx solid $color-line;

  &__cover {
    width: 150rpx;
    height: 150rpx;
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
    font-size: 28rpx;
    font-weight: 600;
    line-height: 1.45;
    color: $color-ink;
  }

  &__meta {
    font-size: 21rpx;
    color: $color-faint;
  }

  &__price {
    margin-top: auto;
    color: var(--brand-primary);
    font-weight: 700;
    display: flex;
    align-items: baseline;

    .currency {
      font-size: 20rpx;
    }

    .num {
      font-size: 34rpx;
    }

    .unit {
      font-size: 19rpx;
      color: $color-muted;
      font-weight: 400;
      margin-left: 2rpx;
    }
  }
}

.rows {
  display: flex;
  flex-direction: column;
}

.row {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 28rpx;
  padding: 16rpx 0;

  &--column {
    flex-direction: column;
    gap: 8rpx;
    align-items: flex-start;
  }

  &__label {
    font-size: 24rpx;
    color: $color-muted;
    flex-shrink: 0;
  }

  &__value {
    font-size: 25rpx;
    color: $color-ink;
    text-align: right;

    &--success {
      color: $color-success;
    }
  }

  &__note {
    width: 100%;
    padding: 14rpx 16rpx;
    border-radius: $radius-sm;
    background: $color-surface-alt;
    font-size: 23rpx;
    line-height: 1.6;
    color: $color-ink-2;
  }

  &--tap {
    &:active {
      opacity: 0.7;
    }
  }

  &__value--pick {
    display: flex;
    align-items: center;
    gap: 6rpx;
  }

  &__cut {
    color: var(--brand-primary);
    font-weight: 700;
  }

  &__hint {
    color: $color-faint;
  }
}

.coupons {
  display: flex;
  flex-direction: column;
  gap: 12rpx;
  margin-top: 16rpx;
  padding-top: 16rpx;
  border-top: 1rpx dashed $color-line-strong;
}

.coupon {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16rpx;
  padding: 18rpx 20rpx;
  border-radius: $radius-md;
  border: 2rpx solid transparent;
  background: $color-surface-alt;

  &.is-active {
    border-color: var(--brand-primary);
    background: var(--brand-soft, #fdeee8);
  }

  &__body {
    flex: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 4rpx;
  }

  &__name {
    font-size: 25rpx;
    font-weight: 600;
    color: $color-ink;
  }

  &__meta {
    font-size: 20rpx;
    color: $color-muted;
  }
}

.total {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  margin-top: 12rpx;
  padding-top: 20rpx;
  border-top: 1rpx dashed $color-line-strong;

  &__label {
    font-size: 24rpx;
    color: $color-muted;
  }

  &__value {
    display: flex;
    align-items: baseline;
    color: var(--brand-primary);
    font-size: 40rpx;
    font-weight: 800;

    .currency {
      font-size: 22rpx;
      margin-right: 2rpx;
    }
  }
}

.channel {
  display: flex;
  align-items: center;
  gap: 16rpx;
  padding: 20rpx;
  border-radius: $radius-md;
  border: 2rpx solid transparent;
  background: $color-surface-alt;
  margin-bottom: 14rpx;

  &:last-child {
    margin-bottom: 0;
  }

  &.is-active {
    border-color: var(--brand-primary);
    background: var(--brand-soft, #fdeee8);
  }

  &__icon {
    width: 66rpx;
    height: 66rpx;
    border-radius: 18rpx;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  &__body {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 4rpx;
  }

  &__name {
    font-size: 26rpx;
    font-weight: 600;
    color: $color-ink;
  }

  &__desc {
    font-size: 20rpx;
    color: $color-faint;
  }
}

.radio {
  width: 36rpx;
  height: 36rpx;
  border-radius: 50%;
  border: 2rpx solid $color-line-strong;
  display: flex;
  align-items: center;
  justify-content: center;

  &__dot {
    width: 18rpx;
    height: 18rpx;
    border-radius: 50%;
    background: transparent;
  }

  &.is-checked {
    border-color: var(--brand-primary);

    .radio__dot {
      background: var(--brand-primary);
    }
  }
}

.policy {
  display: flex;
  align-items: flex-start;
  gap: 12rpx;

  &__body {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 6rpx;
  }

  &__title {
    font-size: 25rpx;
    font-weight: 600;
    color: $color-ink;
  }

  &__desc {
    font-size: 21rpx;
    line-height: 1.65;
    color: $color-muted;
  }
}

.bottom-space {
  height: 170rpx;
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
  gap: 24rpx;
  padding: 16rpx 32rpx;
  background: rgba(255, 255, 255, 0.97);
  backdrop-filter: blur(18rpx);
  box-shadow: 0 -8rpx 30rpx rgba(72, 52, 34, 0.07);
  @include safe-bottom(16rpx);

  &__price {
    display: flex;
    align-items: baseline;
    gap: 6rpx;
  }

  &__label {
    font-size: 21rpx;
    color: $color-muted;
  }

  &__value {
    font-size: 38rpx;
    font-weight: 800;
    color: var(--brand-primary);
  }
}
</style>
