<template>
  <view class="page" :style="themeVars">
    <view class="overview">
      <view class="overview__item">
        <text class="overview__value">{{ myGoods.length }}</text>
        <text class="overview__label">全部服务</text>
      </view>
      <view class="overview__divider" />
      <view class="overview__item">
        <text class="overview__value">{{ onlineCount }}</text>
        <text class="overview__label">上架中</text>
      </view>
      <view class="overview__divider" />
      <view class="overview__item">
        <text class="overview__value">{{ myGoods.length - onlineCount }}</text>
        <text class="overview__label">已下架</text>
      </view>
    </view>

    <view class="filter">
      <lb-segment v-model="filter" :options="filters" />
    </view>

    <view class="list">
      <view v-for="item in filteredGoods" :key="item.id" class="goods">
        <view class="goods__main" @tap="edit(item)">
          <view class="goods__cover-wrap">
            <image class="goods__cover" :src="item.cover" mode="aspectFill" />
            <view class="goods__status" :class="{ 'is-off': !item.online }">{{ item.online ? '上架中' : '已下架' }}</view>
          </view>
          <view class="goods__info">
            <text class="goods__title">{{ item.title }}</text>
            <text class="goods__meta">{{ item.duration }} · {{ item.serviceArea }}</text>
            <view class="goods__stats">
              <view class="goods__price">
                <text class="currency">¥</text>
                <text class="num">{{ item.price }}</text>
                <text class="unit">{{ item.unit }}</text>
              </view>
              <text class="goods__sold">已售 {{ item.sold }}</text>
            </view>
          </view>
        </view>

        <view v-if="item.forcedOff" class="force">
          <lb-icon name="alert" :size="26" color="#D6453D" />
          <view class="force__body">
            <text class="force__title">该服务已被平台强制下架</text>
            <text class="force__reason">{{ item.forceReason }}</text>
          </view>
          <text class="force__action" @tap="edit(item)">去修改</text>
        </view>

        <view class="goods__foot">
          <view class="toggle" @tap="toggle(item)">
            <text class="toggle__label">{{ item.online ? '下架服务' : '上架服务' }}</text>
            <view class="switch" :class="{ 'is-on': item.online }">
              <view class="switch__knob" />
            </view>
          </view>
          <view class="goods__actions">
            <lb-button variant="ghost" size="sm" @tap="edit(item)">编辑</lb-button>
            <lb-button v-if="!item.online && !item.forcedOff" size="sm" @tap="toggle(item)">重新上架</lb-button>
          </view>
        </view>
      </view>

      <lb-empty
        v-if="!filteredGoods.length"
        icon="bag"
        title="还没有服务商品"
        desc="发布第一条本地玩法，让更多人认识你"
        action="发布服务"
        @action="create"
      />
    </view>

    <view class="bottom-space" />

    <view class="footer">
      <lb-button block size="lg" icon="plus" @tap="create">发布新服务</lb-button>
    </view>
  </view>
</template>

<script setup>
import { computed, ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { themeVars } from '@/store/app'
import { myGoods, loadMyGoods, toggleGoodsOnline } from '@/store/goods'
import { isGuide } from '@/store/user'
import { toast, confirm } from '@/utils/format'

const filter = ref('all')

const filters = [
  { label: '全部', value: 'all' },
  { label: '上架中', value: 'online' },
  { label: '已下架', value: 'offline' }
]

const onlineCount = computed(() => myGoods.value.filter((item) => item.online).length)

const filteredGoods = computed(() => {
  if (filter.value === 'online') return myGoods.value.filter((item) => item.online)
  if (filter.value === 'offline') return myGoods.value.filter((item) => !item.online)
  return myGoods.value
})

onLoad(() => {
  if (!isGuide.value) {
    toast('请先切换为地陪视角')
    setTimeout(() => uni.navigateBack(), 800)
    return
  }
  loadMyGoods().catch((err) => toast(err.message))
})

async function toggle(item) {
  if (item.forcedOff) {
    uni.showModal({
      title: '无法直接上架',
      content: item.forceReason,
      showCancel: false,
      confirmText: '去修改',
      confirmColor: '#E8603C',
      success: () => edit(item)
    })
    return
  }
  if (item.online) {
    const ok = await confirm('下架后前台将不再展示该服务，可随时重新上架。', '下架服务')
    if (!ok) return
    toggleGoodsOnline(item.id)
    toast('已下架')
  } else {
    toggleGoodsOnline(item.id)
    toast('已上架，等待平台展示')
  }
}

function edit(item) {
  uni.navigateTo({ url: `/pages/goods/edit?id=${item.id}` })
}

function create() {
  uni.navigateTo({ url: '/pages/goods/edit' })
}
</script>

<style lang="scss" scoped>
.page {
  padding: 24rpx 32rpx 0;
}

.overview {
  display: flex;
  align-items: center;
  padding: 28rpx 0;
  border-radius: $radius-lg;
  background: var(--brand-gradient, linear-gradient(135deg, #f89b70, #e8603c));
  box-shadow: var(--brand-shadow, 0 18rpx 44rpx rgba(200, 74, 42, 0.22));

  &__item {
    flex: 1;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 4rpx;
  }

  &__value {
    font-size: 44rpx;
    font-weight: 800;
    color: #fff;
    line-height: 1.1;
  }

  &__label {
    font-size: 20rpx;
    color: rgba(255, 255, 255, 0.78);
  }

  &__divider {
    width: 1rpx;
    height: 44rpx;
    background: rgba(255, 255, 255, 0.28);
  }
}

.filter {
  margin-top: 30rpx;
}

.list {
  display: flex;
  flex-direction: column;
  gap: 22rpx;
  margin-top: 24rpx;
}

.goods {
  padding: 24rpx;
  border-radius: $radius-lg;
  background: $color-surface;
  box-shadow: $shadow-card;

  &__main {
    display: flex;
    gap: 18rpx;
  }

  &__cover-wrap {
    position: relative;
    width: 176rpx;
    height: 176rpx;
    border-radius: $radius-md;
    overflow: hidden;
    flex-shrink: 0;
  }

  &__cover {
    width: 100%;
    height: 100%;
  }

  &__status {
    position: absolute;
    left: 0;
    top: 0;
    height: 36rpx;
    padding: 0 12rpx;
    background: rgba(47, 158, 107, 0.9);
    color: #fff;
    font-size: 18rpx;
    line-height: 36rpx;
    border-bottom-right-radius: $radius-sm;

    &.is-off {
      background: rgba(140, 132, 122, 0.9);
    }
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
    line-height: 1.45;
    color: $color-ink;
    overflow: hidden;
    text-overflow: ellipsis;
    display: -webkit-box;
    -webkit-box-orient: vertical;
    -webkit-line-clamp: 2;
  }

  &__meta {
    font-size: 20rpx;
    color: $color-faint;
  }

  &__stats {
    margin-top: auto;
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
  }

  &__price {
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

    .unit {
      font-size: 18rpx;
      color: $color-muted;
      font-weight: 400;
      margin-left: 2rpx;
    }
  }

  &__sold {
    font-size: 19rpx;
    color: $color-faint;
  }

  &__foot {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-top: 18rpx;
    padding-top: 16rpx;
    border-top: 1rpx solid $color-line;
  }

  &__actions {
    display: flex;
    align-items: center;
    gap: 12rpx;
  }
}

.force {
  display: flex;
  align-items: flex-start;
  gap: 10rpx;
  margin-top: 16rpx;
  padding: 16rpx;
  border-radius: $radius-md;
  background: #fbeceb;

  &__body {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 4rpx;
  }

  &__title {
    font-size: 22rpx;
    font-weight: 600;
    color: $color-danger;
  }

  &__reason {
    font-size: 20rpx;
    line-height: 1.55;
    color: #a2504a;
  }

  &__action {
    font-size: 21rpx;
    font-weight: 600;
    color: $color-danger;
    flex-shrink: 0;
  }
}

.toggle {
  display: flex;
  align-items: center;
  gap: 10rpx;

  &__label {
    font-size: 21rpx;
    color: $color-muted;
  }
}

.switch {
  width: 72rpx;
  height: 40rpx;
  border-radius: $radius-pill;
  background: $color-line-strong;
  padding: 4rpx;
  transition: background 0.2s ease;

  &__knob {
    width: 32rpx;
    height: 32rpx;
    border-radius: 50%;
    background: #fff;
    box-shadow: 0 2rpx 8rpx rgba(0, 0, 0, 0.16);
    transition: transform 0.2s ease;
  }

  &.is-on {
    background: var(--brand-primary);

    .switch__knob {
      transform: translateX(32rpx);
    }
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
  padding: 16rpx 32rpx;
  background: rgba(255, 255, 255, 0.97);
  backdrop-filter: blur(18rpx);
  box-shadow: 0 -8rpx 30rpx rgba(72, 52, 34, 0.07);
  @include safe-bottom(16rpx);
}
</style>
