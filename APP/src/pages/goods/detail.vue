<template>
  <view class="page" :style="themeVars">
    <view class="hero">
      <swiper class="hero__swiper" :current="current" circular @change="onSwipe">
        <swiper-item v-for="(src, index) in goods.images" :key="index">
          <image class="hero__image" :src="src" mode="aspectFill" @tap="preview(index)" />
        </swiper-item>
      </swiper>
      <view class="hero__mask" />
      <view class="hero__nav">
        <view class="nav-btn" @tap="back">
          <lb-icon name="chevron-left" :size="38" color="#FFFFFF" />
        </view>
        <view class="nav-btn" @tap="share">
          <lb-icon name="share" :size="32" color="#FFFFFF" />
        </view>
      </view>
      <view class="hero__indicator">{{ current + 1 }} / {{ goods.images.length }}</view>
    </view>

    <view class="content">
      <view class="intro-card">
        <view class="guide-row" @tap="openGuide">
          <lb-avatar :src="guide.avatar" :name="guide.name" :size="88" />
          <view class="guide-row__info">
            <view class="guide-row__name-row">
              <text class="guide-row__name">{{ guide.name }}</text>
              <lb-tag type="soft" size="sm">认证地陪</lb-tag>
            </view>
            <view class="guide-row__meta">
              <lb-icon name="star-fill" :size="20" color="#DFA54C" />
              <text class="guide-row__score">{{ guide.rating }}</text>
              <text>{{ guide.reviews }} 条评价 · 服务 {{ guide.orders }} 单</text>
            </view>
          </view>
          <view class="guide-row__link">主页</view>
        </view>

        <text class="title">{{ goods.title }}</text>
        <view class="tags">
          <lb-tag v-for="tag in goods.tags" :key="tag" type="outline">{{ tag }}</lb-tag>
        </view>

        <view class="price-row">
          <view class="price">
            <text class="price__currency">¥</text>
            <text class="price__num">{{ goods.price }}</text>
            <text class="price__unit">{{ goods.unit }}</text>
          </view>
          <text class="price-row__sold">已售 {{ goods.sold }} · 评分 {{ goods.rating }}</text>
        </view>

        <view class="meta">
          <view class="meta__item">
            <lb-icon name="clock" :size="26" color="#4B453D" />
            <text>{{ goods.duration }}</text>
          </view>
          <view class="meta__item">
            <lb-icon name="location" :size="26" color="#4B453D" />
            <text>{{ goods.serviceArea }}</text>
          </view>
        </view>

        <view class="map-card" @tap="openMap">
          <view class="map-card__icon">
            <lb-icon name="navigation" :size="30" color="var(--brand-primary)" />
          </view>
          <view class="map-card__body">
            <text class="map-card__title">距你 {{ goods.distance }}</text>
            <text class="map-card__desc">天地图测距 · 点击查看服务点位置</text>
          </view>
          <lb-icon name="chevron-right" :size="24" color="#B7AFA4" />
        </view>

        <view class="promise">
          <view class="promise__item">
            <lb-icon name="shield" :size="22" color="#2F9E6B" />
            <text>实名认证</text>
          </view>
          <view class="promise__item">
            <lb-icon name="lock" :size="22" color="#2F9E6B" />
            <text>支付担保</text>
          </view>
          <view class="promise__item" @tap="callService">
            <lb-icon name="phone" :size="22" color="#2F9E6B" />
            <text>全天客服</text>
          </view>
        </view>
      </view>

      <view class="block">
        <lb-section-head title="关于这次服务" />
        <text class="desc">{{ goods.desc }}</text>
      </view>

      <view class="block">
        <lb-section-head title="服务包含" />
        <view class="list">
          <view v-for="item in goods.includes" :key="item" class="list__item">
            <lb-icon name="check-circle" :size="28" color="#2F9E6B" />
            <text>{{ item }}</text>
          </view>
        </view>
        <text class="sub-title">不包含</text>
        <view class="list">
          <view v-for="item in goods.excludes" :key="item" class="list__item list__item--exclude">
            <lb-icon name="close" :size="24" color="#B7AFA4" />
            <text>{{ item }}</text>
          </view>
        </view>
      </view>

      <view class="block">
        <lb-section-head title="服务规则" />
        <view class="rules">
          <view v-for="(item, index) in goods.rules" :key="item" class="rule">
            <text class="rule__index">{{ index + 1 }}</text>
            <text class="rule__text">{{ item }}</text>
          </view>
        </view>
        <view class="notice">
          <lb-icon name="alert" :size="28" color="#D99A2B" />
          <text class="notice__text">{{ goods.notice }}</text>
        </view>
      </view>

      <view class="block">
        <lb-section-head title="真实评价" :sub="`${reviewTotal} 条`" more="查看全部" @more="openReviews" />
        <view class="reviews">
          <view v-for="item in allReviews" :key="item.id" class="review">
            <view class="review__head">
              <lb-avatar :src="item.avatar" :name="item.name" :size="60" />
              <view class="review__user">
                <text class="review__name">{{ item.name }}</text>
                <lb-stars :value="item.rating" :size="19" />
              </view>
              <text class="review__time">{{ item.time.slice(5, 10) }}</text>
            </view>
            <text class="review__content">{{ item.content }}</text>
            <view class="review__tags">
              <text v-for="tag in item.tags" :key="tag">{{ tag }}</text>
            </view>
            <view v-if="item.reply" class="review__reply">
              <text class="review__reply-label">商家回复</text>
              <text class="review__reply-text">{{ item.reply }}</text>
            </view>
          </view>
        </view>
      </view>

      <view class="block">
        <lb-section-head title="预约须知" />
        <text class="desc">下单后地陪会在 30 分钟内确认；服务开始前 24 小时可免费取消。支付成功并签署隐私授权后，可查看双方真实联系电话。</text>
        <text class="desc desc--muted">如遇天气、路况等不可控因素，地陪会提前与你沟通调整行程。</text>
      </view>
    </view>

    <view class="bottom-space" />

    <view class="footer">
      <view class="footer__icon" @tap="toggleLike">
        <lb-icon :name="liked ? 'heart-fill' : 'heart'" :size="34" :color="liked ? '#E8603C' : '#4B453D'" />
        <text :class="{ 'is-liked': liked }">收藏</text>
      </view>
      <view class="footer__icon" @tap="consult">
        <lb-icon name="message" :size="32" color="#4B453D" />
        <text>咨询</text>
      </view>
      <lb-button size="lg" custom-style="flex:1" @tap="openBooking">
        立即预约 · ¥{{ formatPrice(total) }}
      </lb-button>
    </view>

    <lb-sheet v-model:visible="bookingVisible" title="预约服务">
      <view class="booking">
        <view class="booking__row">
          <text class="booking__label">服务日期</text>
          <picker mode="date" :value="date" :start="minDate" :end="maxDate" @change="onDateChange">
            <view class="booking__picker">
              <text>{{ date }}</text>
              <text class="booking__week">{{ weekdayLabel(date) }}</text>
              <lb-icon name="chevron-right" :size="22" color="#B7AFA4" />
            </view>
          </picker>
        </view>
        <view class="booking__row">
          <text class="booking__label">出行人数</text>
          <view class="stepper">
            <view class="stepper__btn" :class="{ 'is-disabled': people <= 1 }" @tap="changePeople(-1)">
              <lb-icon name="minus" :size="24" color="#4B453D" />
            </view>
            <text class="stepper__value">{{ people }}</text>
            <view class="stepper__btn" :class="{ 'is-disabled': people >= 6 }" @tap="changePeople(1)">
              <lb-icon name="plus" :size="24" color="#4B453D" />
            </view>
          </view>
        </view>
        <view class="booking__note">
          <text class="booking__label">需求备注</text>
          <textarea
            v-model="note"
            name="bookingNote"
            class="booking__textarea"
            placeholder="告诉地陪你想要的节奏、忌口或特别安排（选填）"
            placeholder-class="booking__placeholder"
            maxlength="200"
            :auto-height="true"
          />
        </view>
        <view class="booking__summary">
          <text class="booking__summary-label">{{ goods.price }} 元{{ goods.unit === '/ 人' ? ` × ${people} 人` : '' }}</text>
          <view class="booking__total">
            <text class="booking__total-label">合计</text>
            <text class="booking__total-value">¥{{ formatPrice(total) }}</text>
          </view>
        </view>
        <lb-button block size="lg" @tap="goConfirm">确认预约</lb-button>
        <text class="booking__tip">确认后将锁定价格与服务信息，支付成功即预约生效</text>
      </view>
    </lb-sheet>
  </view>
</template>

<script setup>
import { computed, ref } from 'vue'
import { onLoad, onShareAppMessage } from '@dcloudio/uni-app'
import { themeVars } from '@/store/app'
import { findGoods, loadGoodsDetail, loadGoodsReviews } from '@/store/goods'
import { orderStore } from '@/store/order'
import { userStore } from '@/store/user'
import { findGuide, guidesStore, loadGuides } from '@/store/catalog'
import { formatPrice, offsetDate, weekdayLabel, toast } from '@/utils/format'
import { get, post } from '@/utils/request'

const goodsId = ref('')
const current = ref(0)
const liked = ref(false)
const servicePhone = ref('400-820-1234')
const bookingVisible = ref(false)
const date = ref(offsetDate(1))
const people = ref(2)
const note = ref('')
const reviews = ref([])

const minDate = offsetDate(1)
const maxDate = offsetDate(120)

const emptyGoods = {
  id: '',
  guideId: '',
  title: '',
  type: '',
  price: 0,
  unit: '',
  duration: '',
  region: [],
  cover: '',
  images: [],
  tags: [],
  sold: 0,
  rating: 0,
  reviews: 0,
  reviewCount: 0,
  distance: '',
  serviceArea: '',
  desc: '',
  includes: [],
  excludes: [],
  rules: [],
  notice: ''
}

onLoad(async (options) => {
  goodsId.value = options.id || ''
  if (!goodsId.value) return
  if (!guidesStore.list.length) loadGuides().catch(() => {})
  try {
    await loadGoodsDetail(goodsId.value)
    liked.value = !!findGoods(goodsId.value)?.favorited
  } catch (err) {
    toast(err.message)
  }
  try {
    reviews.value = await loadGoodsReviews(goodsId.value)
  } catch (err) {
    reviews.value = []
  }
  if (userStore.loggedIn) {
    post(`/api/footprints/${goodsId.value}`).catch(() => {})
  }
})

const goods = computed(() => findGoods(goodsId.value) || emptyGoods)
const guide = computed(() => findGuide(goods.value.guideId))
const total = computed(() => (goods.value.unit === '/ 人' ? goods.value.price * people.value : goods.value.price))

const orderReviews = computed(() =>
  orderStore.list
    .filter((item) => item.goodsId === goods.value.id && item.reviewed && item.review)
    .map((item) => ({
      id: `o_${item.id}`,
      name: item.tourist.name,
      avatar: item.tourist.avatar,
      rating: item.rating || 5,
      content: item.review,
      time: item.createdAt,
      tags: []
    }))
)

const allReviews = computed(() => [...orderReviews.value, ...reviews.value])

const reviewTotal = computed(() => (goods.value.reviewCount || 0) + orderReviews.value.length)

function onSwipe(event) {
  current.value = event.detail.current
}

function preview(index) {
  uni.previewImage({ urls: goods.value.images, current: goods.value.images[index] })
}

function onDateChange(event) {
  date.value = event.detail.value
}

function changePeople(step) {
  const next = people.value + step
  if (next < 1 || next > 6) return
  people.value = next
}

onShareAppMessage(() => ({
  title: findGoods(goodsId.value)?.title || '旅伴 · 找到懂你的本地地陪',
  path: `/pages/goods/detail?id=${goodsId.value}`
}))

async function toggleLike() {
  if (!userStore.loggedIn) {
    toast('登录后即可收藏')
    return
  }
  try {
    const data = await post(`/api/goods/${goodsId.value}/favorite`)
    liked.value = !!data.favorited
    toast(liked.value ? '已收藏' : '已取消收藏')
  } catch (error) {
    toast(error.message)
  }
}

async function callService() {
  try {
    const data = await get('/api/settings/public')
    if (data?.servicePhone) servicePhone.value = data.servicePhone
  } catch (error) {
    /* 使用默认号码 */
  }
  // #ifdef H5
  uni.setClipboardData({
    data: servicePhone.value,
    success: () => toast(`客服电话 ${servicePhone.value} 已复制`)
  })
  // #endif
  // #ifndef H5
  uni.makePhoneCall({ phoneNumber: servicePhone.value })
  // #endif
}

function consult() {
  if (!userStore.loggedIn) {
    uni.navigateTo({ url: '/pages/login/index' })
    return
  }
  toast('已发起咨询，地陪会尽快回复')
}

function openBooking() {
  bookingVisible.value = true
}

function goConfirm() {
  if (!userStore.loggedIn) {
    uni.navigateTo({ url: '/pages/login/index' })
    return
  }
  bookingVisible.value = false
  const query = [
    `id=${goods.value.id}`,
    `date=${date.value}`,
    `people=${people.value}`,
    `note=${encodeURIComponent(note.value)}`
  ].join('&')
  uni.navigateTo({ url: `/pages/order/confirm?${query}` })
}

function openMap() {
  const coords = {
    成都: { latitude: 30.657, longitude: 104.083 },
    杭州: { latitude: 30.245, longitude: 120.15 },
    大理: { latitude: 25.606, longitude: 100.267 }
  }
  const point = coords[guide.value.city] || coords['成都']
  uni.openLocation({
    ...point,
    name: goods.value.serviceArea,
    address: goods.value.serviceArea,
    fail: () => toast('当前环境不支持打开地图')
  })
}

function share() {
  toast('分享链接已生成')
}

function openGuide() {
  const id = goods.value.guideId || guide.value?.id
  if (!id) return
  uni.navigateTo({ url: `/pages/guide/detail?id=${id}` })
}

function openReviews() {
  if (!goodsId.value) return
  uni.navigateTo({ url: `/pages/goods/reviews?id=${goodsId.value}` })
}

function back() {
  uni.navigateBack()
}
</script>

<style lang="scss" scoped>
.page {
  background: $color-bg;
}

.hero {
  position: relative;
  height: 640rpx;
  background: $color-ink;

  &__swiper {
    width: 100%;
    height: 100%;
  }

  &__image {
    width: 100%;
    height: 100%;
  }

  &__mask {
    position: absolute;
    top: 0;
    right: 0;
    bottom: 0;
    left: 0;
    background: linear-gradient(180deg, rgba(20, 16, 12, 0.4) 0%, rgba(20, 16, 12, 0) 32%, rgba(20, 16, 12, 0.12) 100%);
    pointer-events: none;
  }

  &__nav {
    position: absolute;
    left: 24rpx;
    right: 24rpx;
    top: calc(var(--status-bar-height) + 20rpx);
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  &__indicator {
    position: absolute;
    right: 28rpx;
    bottom: 76rpx;
    height: 40rpx;
    padding: 0 16rpx;
    border-radius: $radius-pill;
    background: rgba(28, 23, 18, 0.4);
    backdrop-filter: blur(8rpx);
    color: #fff;
    font-size: 20rpx;
    line-height: 40rpx;
    letter-spacing: 1rpx;
  }
}

.nav-btn {
  width: 72rpx;
  height: 72rpx;
  border-radius: 50%;
  background: rgba(28, 23, 18, 0.32);
  backdrop-filter: blur(10rpx);
  display: flex;
  align-items: center;
  justify-content: center;
}

.content {
  position: relative;
  margin-top: -56rpx;
  padding: 0 28rpx;
  border-radius: 44rpx 44rpx 0 0;
  background: $color-bg;
  z-index: 2;
}

.intro-card {
  padding: 28rpx;
  border-radius: $radius-lg;
  background: $color-surface;
  box-shadow: $shadow-card;
  transform: translateY(-24rpx);
}

.guide-row {
  display: flex;
  align-items: center;
  gap: 18rpx;

  &__info {
    flex: 1;
    min-width: 0;
  }

  &__name-row {
    display: flex;
    align-items: center;
    gap: 10rpx;
  }

  &__name {
    font-size: 30rpx;
    font-weight: 700;
    color: $color-ink;
  }

  &__meta {
    display: flex;
    align-items: center;
    gap: 5rpx;
    margin-top: 6rpx;
    font-size: 21rpx;
    color: $color-muted;
  }

  &__score {
    font-weight: 700;
    color: #9a6a1c;
    margin-right: 4rpx;
  }

  &__link {
    height: 52rpx;
    padding: 0 22rpx;
    border-radius: $radius-pill;
    border: 1.5rpx solid var(--brand-tint, #f8d5c7);
    color: var(--brand-primary);
    font-size: 22rpx;
    line-height: 49rpx;
  }
}

.title {
  display: block;
  margin-top: 24rpx;
  font-size: 44rpx;
  line-height: 1.35;
  font-weight: 800;
  letter-spacing: 0.5rpx;
  color: $color-ink;
}

.tags {
  display: flex;
  flex-wrap: wrap;
  gap: 10rpx;
  margin-top: 16rpx;
}

.price-row {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  margin-top: 22rpx;

  &__sold {
    font-size: 21rpx;
    color: $color-faint;
    padding-bottom: 8rpx;
  }
}

.price {
  display: flex;
  align-items: baseline;
  color: var(--brand-primary);

  &__currency {
    font-size: 26rpx;
    font-weight: 700;
  }

  &__num {
    font-size: 58rpx;
    font-weight: 800;
    letter-spacing: -1rpx;
    line-height: 1;
  }

  &__unit {
    font-size: 22rpx;
    color: $color-muted;
    font-weight: 400;
    margin-left: 4rpx;
  }
}

.meta {
  display: flex;
  flex-wrap: wrap;
  gap: 30rpx;
  margin-top: 22rpx;
  padding-top: 20rpx;
  border-top: 1rpx solid $color-line;

  &__item {
    display: flex;
    align-items: center;
    gap: 8rpx;
    font-size: 23rpx;
    color: $color-ink-2;
  }
}

.map-card {
  display: flex;
  align-items: center;
  gap: 16rpx;
  margin-top: 22rpx;
  padding: 20rpx;
  border-radius: $radius-md;
  background: $color-surface-alt;

  &__icon {
    width: 60rpx;
    height: 60rpx;
    border-radius: 50%;
    background: var(--brand-soft, #fdeee8);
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

  &__title {
    font-size: 25rpx;
    font-weight: 600;
    color: $color-ink;
  }

  &__desc {
    font-size: 20rpx;
    color: $color-faint;
  }
}

.promise {
  display: flex;
  align-items: center;
  gap: 28rpx;
  margin-top: 22rpx;
  padding-top: 18rpx;
  border-top: 1rpx solid $color-line;

  &__item {
    display: flex;
    align-items: center;
    gap: 5rpx;
    font-size: 20rpx;
    color: $color-muted;
  }
}

.block {
  margin-top: 24rpx;
  padding: 28rpx;
  border-radius: $radius-lg;
  background: $color-surface;
  box-shadow: $shadow-card;
}

.desc {
  display: block;
  margin-top: 18rpx;
  font-size: 27rpx;
  line-height: 1.8;
  color: $color-ink-2;

  &--muted {
    margin-top: 12rpx;
    font-size: 23rpx;
    color: $color-muted;
  }
}

.sub-title {
  display: block;
  margin-top: 26rpx;
  font-size: 23rpx;
  font-weight: 600;
  color: $color-muted;
}

.list {
  display: flex;
  flex-direction: column;
  gap: 14rpx;
  margin-top: 18rpx;

  &__item {
    display: flex;
    align-items: flex-start;
    gap: 10rpx;
    font-size: 25rpx;
    line-height: 1.6;
    color: $color-ink-2;

    &--exclude {
      color: $color-muted;
    }
  }
}

.rules {
  display: flex;
  flex-direction: column;
  gap: 14rpx;
  margin-top: 18rpx;
}

.rule {
  display: flex;
  align-items: flex-start;
  gap: 12rpx;

  &__index {
    width: 32rpx;
    height: 32rpx;
    border-radius: 50%;
    background: var(--brand-soft, #fdeee8);
    color: var(--brand-primary);
    font-size: 19rpx;
    line-height: 32rpx;
    text-align: center;
    flex-shrink: 0;
    margin-top: 3rpx;
  }

  &__text {
    flex: 1;
    font-size: 25rpx;
    line-height: 1.6;
    color: $color-ink-2;
  }
}

.notice {
  display: flex;
  align-items: flex-start;
  gap: 10rpx;
  margin-top: 22rpx;
  padding: 18rpx;
  border-radius: $radius-md;
  background: #fdf6e9;

  &__text {
    flex: 1;
    font-size: 22rpx;
    line-height: 1.65;
    color: #8a6425;
  }
}

.reviews {
  display: flex;
  flex-direction: column;
  gap: 24rpx;
  margin-top: 20rpx;
}

.review {
  padding-bottom: 24rpx;
  border-bottom: 1rpx solid $color-line;

  &:last-child {
    padding-bottom: 0;
    border-bottom: none;
  }

  &__head {
    display: flex;
    align-items: center;
    gap: 14rpx;
  }

  &__user {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 4rpx;
  }

  &__name {
    font-size: 24rpx;
    font-weight: 600;
    color: $color-ink;
  }

  &__time {
    font-size: 20rpx;
    color: $color-faint;
  }

  &__content {
    display: block;
    margin-top: 12rpx;
    font-size: 25rpx;
    line-height: 1.7;
    color: $color-ink-2;
  }

  &__tags {
    display: flex;
    gap: 10rpx;
    margin-top: 12rpx;

    text {
      font-size: 19rpx;
      color: var(--brand-primary);
      background: var(--brand-soft, #fdeee8);
      border-radius: $radius-pill;
      padding: 5rpx 12rpx;
    }
  }

  &__reply {
    margin-top: 14rpx;
    padding: 14rpx 16rpx;
    border-radius: $radius-sm;
    background: var(--brand-soft, #fdeee8);
    display: flex;
    flex-direction: column;
    gap: 4rpx;
  }

  &__reply-label {
    font-size: 18rpx;
    font-weight: 600;
    color: var(--brand-primary);
  }

  &__reply-text {
    font-size: 22rpx;
    line-height: 1.6;
    color: $color-ink-2;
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
  gap: 22rpx;
  padding: 16rpx 28rpx;
  background: rgba(255, 255, 255, 0.97);
  backdrop-filter: blur(18rpx);
  box-shadow: 0 -8rpx 30rpx rgba(72, 52, 34, 0.07);
  @include safe-bottom(16rpx);

  &__icon {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 2rpx;
    font-size: 19rpx;
    color: $color-muted;
    width: 72rpx;

    .is-liked {
      color: var(--brand-primary);
    }
  }
}

.booking {
  display: flex;
  flex-direction: column;
  gap: 6rpx;
  padding-bottom: 10rpx;

  &__row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 22rpx 0;
    border-bottom: 1rpx solid $color-line;
  }

  &__label {
    font-size: 26rpx;
    font-weight: 600;
    color: $color-ink;
  }

  &__picker {
    display: flex;
    align-items: center;
    gap: 8rpx;
    font-size: 26rpx;
    color: $color-ink-2;
  }

  &__week {
    font-size: 21rpx;
    color: $color-faint;
  }

  &__note {
    padding: 22rpx 0;
    border-bottom: 1rpx solid $color-line;
  }

  &__textarea {
    width: 100%;
    min-height: 120rpx;
    margin-top: 14rpx;
    padding: 18rpx;
    border-radius: $radius-md;
    background: $color-surface-alt;
    font-size: 24rpx;
    line-height: 1.6;
    color: $color-ink;
  }

  &__placeholder {
    color: $color-faint;
    font-size: 22rpx;
  }

  &__summary {
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
    padding: 24rpx 0;
  }

  &__summary-label {
    font-size: 22rpx;
    color: $color-muted;
  }

  &__total {
    display: flex;
    align-items: baseline;
    gap: 8rpx;
  }

  &__total-label {
    font-size: 22rpx;
    color: $color-muted;
  }

  &__total-value {
    font-size: 40rpx;
    font-weight: 800;
    color: var(--brand-primary);
  }

  &__tip {
    display: block;
    margin-top: 16rpx;
    text-align: center;
    font-size: 20rpx;
    color: $color-faint;
  }
}

.stepper {
  display: flex;
  align-items: center;
  gap: 18rpx;

  &__btn {
    width: 52rpx;
    height: 52rpx;
    border-radius: 50%;
    background: $color-surface-alt;
    border: 1rpx solid $color-line;
    display: flex;
    align-items: center;
    justify-content: center;

    &.is-disabled {
      opacity: 0.35;
    }
  }

  &__value {
    min-width: 44rpx;
    text-align: center;
    font-size: 28rpx;
    font-weight: 600;
    color: $color-ink;
  }
}
</style>
