<template>
  <view class="page" :style="themeVars">
    <view class="head">
      <view class="head__text">
        <text class="head__title">全部消息</text>
        <text class="head__desc">共 {{ list.length }} 条 · 未读 {{ unreadCount }} 条</text>
      </view>
      <view v-if="unreadCount" class="head__action" @tap="handleReadAll">全部已读</view>
    </view>

    <view class="list">
      <view
        v-for="item in list"
        :key="item.id"
        class="notice"
        :class="{ 'is-unread': !item.read }"
        @tap="open(item)"
      >
        <view class="notice__icon" :class="`is-${toneOf(item.type)}`">
          <lb-icon :name="iconOf(item.type)" :size="30" color="#FFFFFF" />
        </view>
        <view class="notice__body">
          <view class="notice__top">
            <text class="notice__title">{{ item.title }}</text>
            <text class="notice__time">{{ item.time }}</text>
          </view>
          <text class="notice__desc">{{ item.desc }}</text>
        </view>
        <view v-if="!item.read" class="notice__dot" />
      </view>

      <lb-empty
        v-if="loaded && !list.length"
        icon="message"
        title="暂无消息"
        desc="订单进度、审核结果与提现状态会在这里通知你"
      />
    </view>

    <view class="bottom-space" />
  </view>
</template>

<script setup>
import { computed, ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import {
  appStore,
  themeVars,
  loadNotifications,
  markNotificationRead,
  markAllNotificationsRead
} from '@/store/app'
import { userStore } from '@/store/user'
import { toast } from '@/utils/format'

const loaded = ref(false)

const list = computed(() => appStore.notifications)
const unreadCount = computed(() => list.value.filter((item) => !item.read).length)

const ICON_MAP = { audit: 'shield', finance: 'wallet', content: 'message', order: 'receipt' }
const TONE_MAP = { audit: 'blue', finance: 'green', content: 'coral', order: 'amber' }
const TAB_PAGES = ['/pages/index/index', '/pages/community/index', '/pages/order/index', '/pages/mine/index']
const FALLBACK_LINK = { order: '/pages/order/index', finance: '/pages/mine/wallet', audit: '/pages/mine/index' }

const iconOf = (type) => ICON_MAP[type] || 'message'
const toneOf = (type) => TONE_MAP[type] || 'coral'

onShow(async () => {
  if (!userStore.loggedIn) {
    toast('请先登录查看消息')
    setTimeout(() => uni.navigateBack(), 800)
    return
  }
  try {
    await loadNotifications()
  } catch (error) {
    toast(error.message)
  }
  loaded.value = true
})

async function handleReadAll() {
  try {
    await markAllNotificationsRead()
    uni.showToast({ title: '已全部标为已读', icon: 'none' })
  } catch (error) {
    toast(error.message)
  }
}

function go(url) {
  if (!url) return
  const path = url.split('?')[0]
  if (TAB_PAGES.includes(path)) {
    uni.switchTab({ url: path })
    return
  }
  uni.navigateTo({ url })
}

async function open(item) {
  if (!item.read) {
    try {
      await markNotificationRead(item.id)
    } catch (error) {
      toast(error.message)
    }
  }
  const link = item.link && item.link.startsWith('/pages/') ? item.link : FALLBACK_LINK[item.type]
  go(link)
}
</script>

<style lang="scss" scoped>
.page {
  padding: 24rpx 32rpx 0;
}

.head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 20rpx;

  &__text {
    display: flex;
    flex-direction: column;
    gap: 6rpx;
  }

  &__title {
    font-size: 34rpx;
    font-weight: 800;
    color: $color-ink;
  }

  &__desc {
    font-size: 20rpx;
    color: $color-faint;
  }

  &__action {
    flex-shrink: 0;
    height: 56rpx;
    padding: 0 26rpx;
    border-radius: $radius-pill;
    background: var(--brand-soft, #fdeee8);
    color: var(--brand-primary);
    font-size: 22rpx;
    font-weight: 600;
    line-height: 56rpx;
  }
}

.list {
  margin-top: 22rpx;
  padding: 4rpx 24rpx;
  border-radius: $radius-lg;
  background: $color-surface;
  box-shadow: $shadow-card;
}

.notice {
  display: flex;
  align-items: flex-start;
  gap: 16rpx;
  padding: 26rpx 0;
  border-bottom: 1rpx solid $color-line;

  &:last-child {
    border-bottom: none;
  }

  &__icon {
    width: 66rpx;
    height: 66rpx;
    border-radius: 22rpx;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;

    &.is-blue {
      background: #3b7c89;
    }

    &.is-green {
      background: #2f9e6b;
    }

    &.is-coral {
      background: var(--brand-primary, #e8603c);
    }

    &.is-amber {
      background: #d99a2b;
    }
  }

  &__body {
    flex: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 8rpx;
  }

  &__top {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    gap: 16rpx;
  }

  &__title {
    flex: 1;
    font-size: 26rpx;
    font-weight: 600;
    color: $color-ink;
    overflow: hidden;
    white-space: nowrap;
    text-overflow: ellipsis;
  }

  &__time {
    flex-shrink: 0;
    font-size: 19rpx;
    color: $color-faint;
  }

  &__desc {
    font-size: 22rpx;
    line-height: 1.6;
    color: $color-muted;
  }

  &__dot {
    width: 12rpx;
    height: 12rpx;
    margin-top: 12rpx;
    border-radius: 50%;
    background: var(--brand-primary, #e8603c);
    flex-shrink: 0;
  }
}

.bottom-space {
  height: 40rpx;
}
</style>
