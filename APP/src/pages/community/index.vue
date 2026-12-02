<template>
  <view class="page" :style="themeVars">
    <view class="head">
      <view class="head__top">
        <view class="head__titles">
          <text class="head__eyebrow">COMMUNITY · 同城现场</text>
          <text class="head__title">社区</text>
        </view>
        <view class="head__actions">
          <view class="city-pill" @tap="goCity">
            <lb-icon name="location" :size="22" color="var(--brand-primary)" />
            <text>{{ appStore.city }}</text>
          </view>
          <view class="publish" @tap="goPublish">
            <lb-icon name="plus" :size="34" color="#FFFFFF" />
          </view>
        </view>
      </view>
      <text class="head__sub">跟着本地人的镜头，看看此刻的城市</text>

      <view class="tabs">
        <view
          v-for="item in tabs"
          :key="item.value"
          class="tabs__item"
          :class="{ 'is-active': tab === item.value }"
          @tap="switchTab(item.value)"
        >
          <text>{{ item.label }}</text>
          <view class="tabs__bar" />
        </view>
      </view>
    </view>

    <view class="feed">
      <lb-post-card
        v-for="post in posts"
        :key="post.id"
        :post="post"
        @tap="goDetail(post.id)"
        @like="likePost"
        @comment="goDetail(post.id)"
        @goods="goGoods"
      />
      <lb-empty
        v-if="!posts.length"
        icon="comment"
        title="这里还没有动态"
        :desc="`${appStore.city}的第一条记录，等你来写`"
        action="发布动态"
        @action="goPublish"
      />
      <lb-load-more v-else :status="loadStatus" />
    </view>
  </view>
</template>

<script setup>
import { computed, ref } from 'vue'
import { onPullDownRefresh, onReachBottom, onShow } from '@dcloudio/uni-app'
import { appStore, themeVars } from '@/store/app'
import { communityStore, toggleLike, loadPosts } from '@/store/community'
import { userStore } from '@/store/user'
import { toast } from '@/utils/format'

const tabs = [
  { label: '同城', value: 'city' },
  { label: '发现', value: 'all' }
]

const tab = ref('city')
const page = ref(1)
const loading = ref(false)
const pageSize = 3

const sourcePosts = computed(() => {
  return tab.value === 'city'
    ? communityStore.posts.filter((item) => item.city === appStore.city)
    : communityStore.posts
})

const posts = computed(() => sourcePosts.value.slice(0, page.value * pageSize))
const hasMore = computed(() => posts.value.length < sourcePosts.value.length)
const loadStatus = computed(() => {
  if (loading.value) return 'loading'
  return hasMore.value ? 'more' : 'nomore'
})

onShow(() => {
  page.value = 1
  if (!communityStore.posts.length) loadPosts().catch(() => {})
})

onPullDownRefresh(async () => {
  page.value = 1
  await loadPosts().catch(() => {})
  uni.stopPullDownRefresh()
  uni.showToast({ title: '已刷新', icon: 'none' })
})

onReachBottom(() => {
  if (loading.value || !hasMore.value) return
  loading.value = true
  setTimeout(() => {
    page.value += 1
    loading.value = false
  }, 500)
})

function switchTab(value) {
  tab.value = value
  page.value = 1
}

async function likePost(post) {
  if (!userStore.loggedIn) {
    uni.navigateTo({ url: '/pages/login/index' })
    return
  }
  try {
    await toggleLike(post.id)
  } catch (err) {
    toast(err.message)
  }
}

function goDetail(id) {
  uni.navigateTo({ url: `/pages/community/detail?id=${id}` })
}

function goGoods(goods) {
  uni.navigateTo({ url: `/pages/goods/detail?id=${goods.id}` })
}

function goCity() {
  uni.navigateTo({ url: '/pages/city/index' })
}

function goPublish() {
  if (!userStore.loggedIn) {
    uni.navigateTo({ url: '/pages/login/index' })
    return
  }
  uni.navigateTo({ url: '/pages/community/publish' })
}
</script>

<style lang="scss" scoped>
.page {
  padding-bottom: 32rpx;
}

.head {
  padding: calc(var(--status-bar-height) + 26rpx) 32rpx 0;
  background: radial-gradient(circle at 90% -20%, var(--brand-soft, #fdeee8) 0%, rgba(255, 255, 255, 0) 60%),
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

  &__actions {
    display: flex;
    align-items: center;
    gap: 14rpx;
  }
}

.city-pill {
  display: flex;
  align-items: center;
  gap: 5rpx;
  height: 64rpx;
  padding: 0 22rpx;
  border-radius: $radius-pill;
  background: rgba(255, 255, 255, 0.8);
  border: 1rpx solid rgba(226, 217, 206, 0.8);
  font-size: 23rpx;
  color: $color-ink-2;
}

.publish {
  width: 72rpx;
  height: 72rpx;
  border-radius: 50%;
  background: var(--brand-gradient, linear-gradient(135deg, #f89b70, #e8603c));
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: var(--brand-shadow, 0 14rpx 30rpx rgba(200, 74, 42, 0.22));
}

.tabs {
  display: flex;
  gap: 44rpx;
  margin-top: 30rpx;

  &__item {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 10rpx;
    font-size: 27rpx;
    color: $color-muted;
    padding-bottom: 8rpx;

    &.is-active {
      color: $color-ink;
      font-weight: 700;
      font-size: 30rpx;

      .tabs__bar {
        background: var(--brand-gradient, linear-gradient(135deg, #f89b70, #e8603c));
      }
    }
  }

  &__bar {
    width: 30rpx;
    height: 6rpx;
    border-radius: $radius-pill;
    background: transparent;
  }
}

.feed {
  display: flex;
  flex-direction: column;
  gap: 22rpx;
  padding: 26rpx 32rpx 0;
}
</style>
