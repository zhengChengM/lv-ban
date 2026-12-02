<template>
  <view class="page" :style="themeVars">
    <view class="balance">
      <view class="balance__head">
        <text class="balance__label">可用余额（元）</text>
        <view class="balance__badge">
          <lb-icon name="shield" :size="20" color="#F4D9A8" />
          <text>资金由平台托管</text>
        </view>
      </view>
      <view class="balance__amount">
        <text class="balance__currency">¥</text>
        <text class="balance__num">{{ formatMoney(walletStore.balance) }}</text>
      </view>
      <view class="balance__sub">
        <view class="balance__sub-item">
          <text class="balance__sub-label">冻结中</text>
          <text class="balance__sub-value">¥{{ formatMoney(walletStore.frozen) }}</text>
        </view>
        <view class="balance__sub-divider" />
        <view class="balance__sub-item">
          <text class="balance__sub-label">累计收入</text>
          <text class="balance__sub-value">¥{{ formatMoney(walletStore.totalIncome) }}</text>
        </view>
      </view>
      <view class="balance__action" @tap="openWithdraw">提现</view>
    </view>

    <view v-if="stats.length" class="stats">
      <view v-for="item in stats" :key="item.label" class="stat">
        <text class="stat__value">{{ item.value }}</text>
        <text class="stat__label">{{ item.label }}</text>
      </view>
    </view>

    <view
      class="statement-link"
      style="display: flex; align-items: center; justify-content: space-between; margin-top: 16rpx; padding: 22rpx 24rpx; border-radius: 16rpx; background: #fff; box-shadow: 0 8rpx 24rpx rgba(0, 0, 0, 0.05);"
      @tap="uni.navigateTo({ url: '/pages/mine/statement' })"
    >
      <text style="font-size: 24rpx; color: #2f2a24;">查看月度对账单</text>
      <lb-icon name="chevron-right" :size="22" color="#C9C1B6" />
    </view>

    <view class="rule">
      <view class="rule__icon">
        <lb-icon name="receipt" :size="30" color="var(--brand-primary)" />
      </view>
      <view class="rule__body">
        <text class="rule__title">分佣规则</text>
        <text class="rule__desc">订单完成后自动分佣，平台收取 {{ commissionRate }}%，地陪获得 {{ 100 - commissionRate }}%。分佣明细与订单强关联，可随时对账。</text>
      </view>
    </view>

    <view class="records">
      <view class="records__head">
        <text class="records__title">收支明细</text>
        <lb-segment v-model="filter" :options="filters" />
      </view>

      <view class="record-list">
        <view v-for="item in filteredRecords" :key="item.id" class="record" @tap="openRecord(item)">
          <view class="record__icon" :class="item.amount > 0 ? 'is-income' : 'is-expense'">
            <lb-icon :name="item.amount > 0 ? 'arrow-up' : 'arrow-right'" :size="26" :color="item.amount > 0 ? '#2F9E6B' : '#8C847A'" />
          </view>
          <view class="record__body">
            <text class="record__title">{{ item.title }}</text>
            <text class="record__time">{{ item.time }}{{ item.status ? ` · ${item.status}` : '' }}</text>
          </view>
          <view class="record__right">
            <text class="record__amount" :class="{ 'is-income': item.amount > 0 }">
              {{ item.amount > 0 ? '+' : '' }}{{ formatMoney(item.amount) }}
            </text>
            <text v-if="item.status === '审核中'" class="record__status">审核中</text>
          </view>
        </view>

        <lb-empty v-if="!filteredRecords.length" icon="wallet" title="暂无收支记录" desc="完成订单后，分佣会自动进入钱包" />
      </view>
    </view>

    <view class="bottom-space" />

    <lb-sheet v-model:visible="withdrawVisible" title="申请提现">
      <view class="withdraw">
        <text class="withdraw__label">提现金额</text>
        <view class="withdraw__field">
          <text class="withdraw__currency">¥</text>
          <input
            v-model="amount"
            name="withdrawAmount"
            class="withdraw__input"
            type="digit"
            placeholder="0.00"
            placeholder-class="withdraw__ph"
          />
          <text class="withdraw__all" @tap="fillAll">全部提现</text>
        </view>
        <view class="withdraw__hint">
          <text>可提现 ¥{{ formatMoney(walletStore.balance) }}</text>
          <text>单笔最低 {{ walletStore.withdrawMin }} 元</text>
        </view>

        <text class="withdraw__label withdraw__label--mt">收款账户</text>
        <view class="accounts">
          <view
            v-for="item in accounts"
            :key="item"
            class="account"
            :class="{ 'is-active': account === item }"
            @tap="account = item"
          >
            <lb-icon :name="item === '银行卡' ? 'wallet' : 'message'" :size="26" :color="account === item ? '#FFFFFF' : '#8C847A'" />
            <text>{{ item }}</text>
          </view>
        </view>

        <view class="withdraw__notice">
          <lb-icon name="alert" :size="26" color="#D99A2B" />
          <text>提现申请提交后进入人工审核，预计 1-2 个工作日到账；审核期间金额冻结，驳回后自动解冻。</text>
        </view>

        <lb-button block size="lg" custom-style="margin-top: 26rpx" :loading="submitting" @tap="submit">
          提交提现申请
        </lb-button>
      </view>
    </lb-sheet>
  </view>
</template>

<script setup>
import { computed, ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { themeVars } from '@/store/app'
import { walletStore, loadWallet, withdraw } from '@/store/wallet'
import { isGuide } from '@/store/user'
import { formatMoney, toast } from '@/utils/format'
import { get } from '@/utils/request'

const filter = ref('all')
const commissionRate = ref(15)
const overview = ref(null)
const withdrawVisible = ref(false)
const amount = ref('')
const account = ref('支付宝')
const submitting = ref(false)

const filters = [
  { label: '全部', value: 'all' },
  { label: '收入', value: 'income' },
  { label: '支出', value: 'expense' }
]

const accounts = ['支付宝', '微信零钱', '银行卡']

const filteredRecords = computed(() => {
  if (filter.value === 'income') return walletStore.records.filter((item) => item.amount > 0)
  if (filter.value === 'expense') return walletStore.records.filter((item) => item.amount < 0)
  return walletStore.records
})

const stats = computed(() => {
  const data = overview.value
  if (!data) return []
  return [
    { label: '本月收入', value: `¥${formatMoney(data.monthIncome)}` },
    { label: '本月订单', value: data.monthOrders },
    { label: '待服务', value: data.pending },
    { label: '待评价', value: data.toReview }
  ]
})

onLoad(() => {
  if (!isGuide.value) {
    toast('请先切换为地陪视角')
    setTimeout(() => uni.navigateBack(), 800)
    return
  }
  loadWallet().catch((err) => toast(err.message))
  get('/api/guides/me/summary')
    .then((data) => {
      overview.value = data
    })
    .catch(() => {})
  get('/api/settings/public')
    .then((data) => {
      if (data?.commissionRate !== undefined) commissionRate.value = data.commissionRate
    })
    .catch(() => {})
})

function openWithdraw() {
  amount.value = ''
  withdrawVisible.value = true
}

function fillAll() {
  amount.value = String(walletStore.balance)
}

async function submit() {
  if (submitting.value) return
  const result = await withdraw(amount.value, account.value)
  if (!result.ok) {
    toast(result.msg)
    return
  }
  submitting.value = true
  try {
    await loadWallet()
    withdrawVisible.value = false
    uni.showToast({ title: '提现申请已提交', icon: 'success' })
  } catch (err) {
    toast(err.message)
  } finally {
    submitting.value = false
  }
}

function openRecord(item) {
  if (item.orderId) {
    uni.navigateTo({ url: `/pages/order/detail?id=${item.orderId}` })
  } else {
    toast(item.amount > 0 ? '分佣已入账' : '提现记录详情即将上线')
  }
}
</script>

<style lang="scss" scoped>
.page {
  padding: 24rpx 32rpx 0;
}

.balance {
  position: relative;
  padding: 30rpx;
  border-radius: 32rpx;
  overflow: hidden;
  background: linear-gradient(135deg, #2a241e 0%, #4a382b 58%, var(--brand-deep, #c64a2a) 130%);
  box-shadow: 0 20rpx 46rpx rgba(42, 36, 30, 0.28);

  &::after {
    content: '';
    position: absolute;
    right: -80rpx;
    top: -100rpx;
    width: 280rpx;
    height: 280rpx;
    border-radius: 50%;
    border: 1rpx solid rgba(255, 255, 255, 0.12);
  }

  &__head {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  &__label {
    font-size: 21rpx;
    color: rgba(255, 255, 255, 0.62);
    letter-spacing: 1rpx;
  }

  &__badge {
    display: flex;
    align-items: center;
    gap: 5rpx;
    height: 38rpx;
    padding: 0 14rpx;
    border-radius: $radius-pill;
    background: rgba(255, 255, 255, 0.12);
    font-size: 18rpx;
    color: #f4d9a8;
  }

  &__amount {
    display: flex;
    align-items: baseline;
    gap: 6rpx;
    margin-top: 16rpx;
    color: #fff;
  }

  &__currency {
    font-size: 30rpx;
    font-weight: 600;
    opacity: 0.8;
  }

  &__num {
    font-size: 72rpx;
    font-weight: 800;
    letter-spacing: -1rpx;
    line-height: 1.1;
  }

  &__sub {
    display: flex;
    align-items: center;
    margin-top: 22rpx;
  }

  &__sub-item {
    display: flex;
    flex-direction: column;
    gap: 4rpx;
  }

  &__sub-label {
    font-size: 18rpx;
    color: rgba(255, 255, 255, 0.5);
  }

  &__sub-value {
    font-size: 24rpx;
    color: rgba(255, 255, 255, 0.9);
    font-weight: 600;
  }

  &__sub-divider {
    width: 1rpx;
    height: 36rpx;
    background: rgba(255, 255, 255, 0.18);
    margin: 0 34rpx;
  }

  &__action {
    position: absolute;
    right: 30rpx;
    bottom: 32rpx;
    height: 64rpx;
    padding: 0 34rpx;
    border-radius: $radius-pill;
    background: #fff;
    color: $color-ink;
    font-size: 24rpx;
    font-weight: 600;
    line-height: 64rpx;
    box-shadow: 0 10rpx 24rpx rgba(0, 0, 0, 0.2);
  }
}

.stats {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12rpx;
  margin-top: 22rpx;
  padding: 22rpx 12rpx;
  border-radius: $radius-lg;
  background: $color-surface;
  box-shadow: $shadow-card;
}

.stat {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6rpx;

  &__value {
    font-size: 26rpx;
    font-weight: 700;
    color: $color-ink;
  }

  &__label {
    font-size: 18rpx;
    color: $color-faint;
  }
}

.rule {
  display: flex;
  gap: 14rpx;
  margin-top: 22rpx;
  padding: 22rpx;
  border-radius: $radius-lg;
  background: var(--brand-soft, #fdeee8);

  &__icon {
    width: 60rpx;
    height: 60rpx;
    border-radius: 50%;
    background: #fff;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }

  &__body {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 4rpx;
  }

  &__title {
    font-size: 24rpx;
    font-weight: 700;
    color: $color-ink;
  }

  &__desc {
    font-size: 20rpx;
    line-height: 1.6;
    color: $color-muted;
  }
}

.records {
  margin-top: 34rpx;

  &__head {
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
    gap: 20rpx;
  }

  &__title {
    font-size: 32rpx;
    font-weight: 800;
    color: $color-ink;
    flex-shrink: 0;
  }
}

.record-list {
  margin-top: 18rpx;
  padding: 4rpx 24rpx;
  border-radius: $radius-lg;
  background: $color-surface;
  box-shadow: $shadow-card;
}

.record {
  display: flex;
  align-items: center;
  gap: 16rpx;
  padding: 24rpx 0;
  border-bottom: 1rpx solid $color-line;

  &:last-child {
    border-bottom: none;
  }

  &__icon {
    width: 62rpx;
    height: 62rpx;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;

    &.is-income {
      background: #eaf6f0;
    }

    &.is-expense {
      background: $color-surface-alt;
    }
  }

  &__body {
    flex: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 5rpx;
  }

  &__title {
    font-size: 25rpx;
    color: $color-ink;
    overflow: hidden;
    white-space: nowrap;
    text-overflow: ellipsis;
  }

  &__time {
    font-size: 19rpx;
    color: $color-faint;
  }

  &__right {
    display: flex;
    flex-direction: column;
    align-items: flex-end;
    gap: 4rpx;
  }

  &__amount {
    font-size: 27rpx;
    font-weight: 700;
    color: $color-ink;

    &.is-income {
      color: $color-success;
    }
  }

  &__status {
    font-size: 18rpx;
    color: $color-warning;
  }
}

.bottom-space {
  height: 40rpx;
}

.withdraw {
  padding-bottom: 10rpx;

  &__label {
    display: block;
    font-size: 23rpx;
    color: $color-muted;

    &--mt {
      margin-top: 28rpx;
    }
  }

  &__field {
    display: flex;
    align-items: center;
    gap: 8rpx;
    margin-top: 12rpx;
    padding: 0 0 14rpx;
    border-bottom: 1rpx solid $color-line;
  }

  &__currency {
    font-size: 40rpx;
    font-weight: 700;
    color: $color-ink;
  }

  &__input {
    flex: 1;
    font-size: 56rpx;
    font-weight: 800;
    color: $color-ink;
    height: 86rpx;
  }

  &__ph {
    color: #ded7ce;
    font-size: 48rpx;
  }

  &__all {
    font-size: 22rpx;
    color: var(--brand-primary);
    font-weight: 500;
  }

  &__hint {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-top: 10rpx;
    font-size: 20rpx;
    color: $color-faint;
  }

  &__notice {
    display: flex;
    align-items: flex-start;
    gap: 8rpx;
    margin-top: 24rpx;
    padding: 16rpx;
    border-radius: $radius-md;
    background: #fdf6e9;
    font-size: 20rpx;
    line-height: 1.6;
    color: #8a6425;
  }
}

.accounts {
  display: flex;
  gap: 12rpx;
  margin-top: 14rpx;
}

.account {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6rpx;
  height: 76rpx;
  border-radius: $radius-md;
  border: 1rpx solid $color-line;
  background: $color-surface-alt;
  font-size: 22rpx;
  color: $color-ink-2;

  &.is-active {
    background: var(--brand-primary);
    border-color: var(--brand-primary);
    color: #fff;
    font-weight: 500;
  }
}
</style>
