<template>
  <view class="page" :style="themeVars">
    <view class="summary">
      <view class="summary__month">
        <text class="summary__title">{{ statement.month || '本月' }} 对账单</text>
        <text class="summary__sub">{{ statement.count }} 笔记录</text>
      </view>
      <view class="summary__grid">
        <view class="summary__item">
          <text class="summary__label">收入</text>
          <text class="summary__value is-income">¥{{ formatMoney(statement.income) }}</text>
        </view>
        <view class="summary__item">
          <text class="summary__label">支出</text>
          <text class="summary__value is-expense">¥{{ formatMoney(statement.expense) }}</text>
        </view>
        <view class="summary__item">
          <text class="summary__label">净收入</text>
          <text class="summary__value">¥{{ formatMoney(statement.net) }}</text>
        </view>
      </view>
    </view>

    <view v-if="statement.records.length" class="list">
      <view v-for="item in statement.records" :key="item.id" class="row">
        <view class="row__body">
          <text class="row__title">{{ item.title }}</text>
          <text class="row__time">{{ item.time }}</text>
        </view>
        <text class="row__amount" :class="item.amount > 0 ? 'is-income' : 'is-expense'">
          {{ item.amount > 0 ? '+' : '' }}{{ formatMoney(item.amount) }}
        </text>
      </view>
    </view>

    <lb-empty v-else icon="wallet" title="本月暂无账单" desc="完成服务结算后，收入明细会出现在这里" />

    <view class="bottom-space" />
  </view>
</template>

<script setup>
import { ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { themeVars } from '@/store/app'
import { get } from '@/utils/request'
import { formatMoney, toast } from '@/utils/format'

const statement = ref({ month: '', income: 0, expense: 0, net: 0, count: 0, records: [] })

onLoad(async () => {
  try {
    const data = await get('/api/wallet/statement')
    statement.value = { ...statement.value, ...(data || {}) }
  } catch (error) {
    toast(error.message)
  }
})
</script>

<style lang="scss" scoped>
.page {
  padding: 24rpx 32rpx 0;
}

.summary {
  padding: 28rpx;
  border-radius: $radius-lg;
  background: $color-surface;
  box-shadow: $shadow-card;

  &__month {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    margin-bottom: 22rpx;
  }

  &__title {
    font-size: 30rpx;
    font-weight: 700;
    color: $color-ink;
  }

  &__sub {
    font-size: 20rpx;
    color: $color-faint;
  }

  &__grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 12rpx;
  }

  &__item {
    display: flex;
    flex-direction: column;
    gap: 8rpx;
  }

  &__label {
    font-size: 19rpx;
    color: $color-faint;
  }

  &__value {
    font-size: 28rpx;
    font-weight: 700;
    color: $color-ink;
  }
}

.list {
  margin-top: 20rpx;
  padding: 4rpx 24rpx;
  border-radius: $radius-lg;
  background: $color-surface;
  box-shadow: $shadow-card;
}

.row {
  display: flex;
  align-items: center;
  gap: 16rpx;
  padding: 22rpx 0;
  border-bottom: 1rpx solid $color-line;

  &:last-child {
    border-bottom: none;
  }

  &__body {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 6rpx;
  }

  &__title {
    font-size: 24rpx;
    color: $color-ink;
  }

  &__time {
    font-size: 19rpx;
    color: $color-faint;
  }

  &__amount {
    font-size: 26rpx;
    font-weight: 700;
  }
}

.is-income {
  color: $color-success;
}

.is-expense {
  color: #d9534f;
}

.bottom-space {
  height: 50rpx;
}
</style>
