<template>
  <view class="page" :style="themeVars">
    <view class="head">
      <lb-segment v-model="tab" :options="tabs" @change="load" />
      <view class="head__entry" @tap="goCenter">
        <lb-icon name="plus" :size="24" color="var(--brand-primary)" />
        <text>领券</text>
      </view>
    </view>

    <view v-if="list.length" class="list">
      <view v-for="item in list" :key="item.id" class="coupon" :class="{ 'is-off': item.status !== 'unused' }">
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
          <view class="coupon__row">
            <text class="coupon__name">{{ item.name }}</text>
            <text class="coupon__status">{{ statusText(item.status) }}</text>
          </view>
          <text class="coupon__desc">{{ item.description || '下单时自动抵扣' }}</text>
          <text class="coupon__time">{{ timeText(item) }}</text>
        </view>
      </view>
    </view>

    <lb-empty
      v-else-if="loaded"
      icon="ticket"
      title="这里还没有优惠券"
      :desc="tab === 'unused' ? '去领券中心看看，先领券再下单更划算' : '继续旅行，新的优惠正在路上'"
    />

    <view v-if="loaded && !list.length && tab === 'unused'" class="cta">
      <lb-button block @tap="goCenter">去领券</lb-button>
    </view>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { themeVars } from '@/store/app'
import { get } from '@/utils/request'
import { toast } from '@/utils/format'

const tabs = [
  { label: '未使用', value: 'unused' },
  { label: '已使用', value: 'used' },
  { label: '已过期', value: 'expired' }
]

const tab = ref('unused')
const list = ref([])
const loaded = ref(false)

onShow(load)

async function load() {
  try {
    const data = await get('/api/coupons/mine', { status: tab.value })
    list.value = Array.isArray(data) ? data : []
  } catch (error) {
    toast(error.message)
  } finally {
    loaded.value = true
  }
}

function discountLabel(value) {
  return String(Number(value) / 10)
}

function statusText(status) {
  if (status === 'used') return '已使用'
  if (status === 'expired') return '已过期'
  return '未使用'
}

function timeText(item) {
  const end = item.endAt || '长期有效'
  if (item.status === 'used') return `使用时间 ${item.usedAt || '-'}`
  return `有效期至 ${end}`
}

function goCenter() {
  uni.navigateTo({ url: '/pages/coupon/index' })
}
</script>

<style lang="scss" scoped>
.page {
  padding: 24rpx 32rpx 40rpx;
}

.head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20rpx;
  margin-bottom: 22rpx;

  &__entry {
    display: flex;
    align-items: center;
    gap: 4rpx;
    padding: 10rpx 18rpx;
    border-radius: $radius-pill;
    background: var(--brand-soft, #fdeee8);
    font-size: 21rpx;
    color: var(--brand-primary);
    flex-shrink: 0;
  }
}

.list {
  display: flex;
  flex-direction: column;
  gap: 16rpx;
}

.coupon {
  display: flex;
  align-items: stretch;
  gap: 18rpx;
  padding: 20rpx;
  border-radius: $radius-lg;
  background: $color-surface;
  box-shadow: $shadow-card;

  &.is-off {
    .coupon__face {
      background: $color-surface-alt;
      color: $color-faint;
    }

    .coupon__name {
      color: $color-muted;
    }
  }

  &__face {
    width: 150rpx;
    flex-shrink: 0;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 4rpx;
    padding: 12rpx 0;
    border-radius: $radius-md;
    background: var(--brand-soft, #fdeee8);
    color: var(--brand-primary, #e8603c);
  }

  &__value {
    display: flex;
    align-items: baseline;
  }

  &__symbol {
    font-size: 22rpx;
    font-weight: 700;
  }

  &__num {
    font-size: 42rpx;
    font-weight: 800;
    letter-spacing: -1rpx;
  }

  &__unit {
    font-size: 20rpx;
    font-weight: 600;
    margin-left: 2rpx;
  }

  &__threshold {
    font-size: 18rpx;
    color: inherit;
    opacity: 0.8;
  }

  &__main {
    flex: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 6rpx;
    justify-content: center;
  }

  &__row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 14rpx;
  }

  &__name {
    font-size: 26rpx;
    font-weight: 700;
    color: $color-ink;
    flex: 1;
    min-width: 0;
  }

  &__status {
    font-size: 19rpx;
    color: $color-faint;
    flex-shrink: 0;
  }

  &__desc {
    font-size: 21rpx;
    color: $color-muted;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }

  &__time {
    font-size: 19rpx;
    color: $color-faint;
  }
}

.cta {
  margin-top: 26rpx;
}
</style>
