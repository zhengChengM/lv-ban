<template>
  <view class="page" :style="themeVars">
    <view class="hero">
      <view class="hero__body">
        <text class="hero__eyebrow">COUPON CENTER</text>
        <text class="hero__title">领券中心</text>
        <text class="hero__desc">先领券，再出发 · 下单自动抵扣</text>
      </view>
      <view class="hero__entry" @tap="goMine">
        <lb-icon name="ticket" :size="30" color="#FFFFFF" />
        <text>我的券</text>
      </view>
    </view>

    <view v-if="list.length" class="list">
      <view v-for="item in list" :key="item.id" class="coupon" :class="{ 'is-off': !item.canClaim }">
        <view class="coupon__face">
          <view class="coupon__value">
            <template v-if="item.type === 'percent'">
              <text class="coupon__num">{{ discountLabel(item.value) }}</text>
              <text class="coupon__unit">折</text>
            </template>
            <template v-else>
              <text class="coupon__symbol">¥</text>
              <text class="coupon__num">{{ item.value }}</text>
            </template>
          </view>
          <text class="coupon__threshold">满 {{ item.minAmount }} 元可用</text>
        </view>

        <view class="coupon__main">
          <text class="coupon__name">{{ item.name }}</text>
          <text class="coupon__desc">{{ item.description || '下单时自动抵扣' }}</text>
          <text class="coupon__time">
            {{ item.startAt || '即日起' }} 至 {{ item.endAt || '长期有效' }}
          </text>
        </view>

        <view class="coupon__aside">
          <lb-button v-if="item.canClaim" size="sm" :loading="claiming === item.id" @tap="claim(item)">
            领取
          </lb-button>
          <text v-else class="coupon__state">{{ stateText(item) }}</text>
        </view>
      </view>
    </view>

    <lb-empty
      v-else-if="loaded"
      icon="ticket"
      title="暂无可领优惠券"
      desc="新的活动上线后会第一时间出现在这里"
    />
  </view>
</template>

<script setup>
import { ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { themeVars } from '@/store/app'
import { userStore } from '@/store/user'
import { get, post } from '@/utils/request'
import { toast } from '@/utils/format'

const list = ref([])
const loaded = ref(false)
const claiming = ref('')

onShow(load)

async function load() {
  try {
    list.value = await get('/api/coupons')
  } catch (error) {
    toast(error.message)
  } finally {
    loaded.value = true
  }
}

function discountLabel(value) {
  return String(Number(value) / 10)
}

function stateText(item) {
  if (item.soldOut) return '已领完'
  if (item.notStarted) return '未开始'
  return '已领取'
}

async function claim(item) {
  if (!userStore.loggedIn) {
    uni.navigateTo({ url: '/pages/login/index' })
    return
  }
  if (claiming.value) return
  claiming.value = item.id
  try {
    await post(`/api/coupons/${item.id}/claim`)
    toast('领取成功，下单可用')
    await load()
  } catch (error) {
    toast(error.message)
  } finally {
    claiming.value = ''
  }
}

function goMine() {
  if (!userStore.loggedIn) {
    uni.navigateTo({ url: '/pages/login/index' })
    return
  }
  uni.navigateTo({ url: '/pages/coupon/mine' })
}
</script>

<style lang="scss" scoped>
.page {
  padding: 24rpx 32rpx 40rpx;
}

.hero {
  display: flex;
  align-items: center;
  gap: 18rpx;
  padding: 34rpx 30rpx;
  border-radius: $radius-lg;
  background: linear-gradient(125deg, #2b2520 0%, #4a3b2f 55%, var(--brand-deep, #c64a2a) 130%);
  box-shadow: 0 18rpx 40rpx rgba(43, 37, 32, 0.22);

  &__body {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 6rpx;
  }

  &__eyebrow {
    font-size: 16rpx;
    letter-spacing: 3rpx;
    color: rgba(255, 255, 255, 0.5);
  }

  &__title {
    font-size: 40rpx;
    font-weight: 800;
    letter-spacing: 1rpx;
    color: #fff;
  }

  &__desc {
    font-size: 21rpx;
    color: rgba(255, 255, 255, 0.72);
  }

  &__entry {
    display: flex;
    align-items: center;
    gap: 8rpx;
    padding: 12rpx 18rpx;
    border-radius: $radius-pill;
    background: rgba(255, 255, 255, 0.16);
    font-size: 21rpx;
    color: #fff;
    flex-shrink: 0;
  }
}

.list {
  display: flex;
  flex-direction: column;
  gap: 18rpx;
  margin-top: 22rpx;
}

.coupon {
  display: flex;
  align-items: stretch;
  gap: 18rpx;
  padding: 22rpx;
  border-radius: $radius-lg;
  background: $color-surface;
  box-shadow: $shadow-card;

  &.is-off {
    .coupon__face,
    .coupon__name {
      opacity: 0.55;
    }
  }

  &__face {
    width: 168rpx;
    flex-shrink: 0;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 6rpx;
    padding: 14rpx 0;
    border-radius: $radius-md;
    background: var(--brand-soft, #fdeee8);
    color: var(--brand-primary, #e8603c);
  }

  &__value {
    display: flex;
    align-items: baseline;
  }

  &__symbol {
    font-size: 24rpx;
    font-weight: 700;
  }

  &__num {
    font-size: 46rpx;
    font-weight: 800;
    letter-spacing: -1rpx;
  }

  &__unit {
    font-size: 22rpx;
    font-weight: 600;
    margin-left: 2rpx;
  }

  &__threshold {
    font-size: 19rpx;
    color: $color-muted;
  }

  &__main {
    flex: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 6rpx;
    justify-content: center;
  }

  &__name {
    font-size: 27rpx;
    font-weight: 700;
    color: $color-ink;
  }

  &__desc {
    font-size: 21rpx;
    line-height: 1.5;
    color: $color-muted;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
  }

  &__time {
    font-size: 19rpx;
    color: $color-faint;
  }

  &__aside {
    display: flex;
    align-items: center;
    flex-shrink: 0;
  }

  &__state {
    font-size: 21rpx;
    color: $color-faint;
    padding: 0 8rpx;
  }
}
</style>
