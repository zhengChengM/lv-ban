<template>
  <view class="page" :style="themeVars">
    <view class="hero">
      <view class="hero__top">
        <view class="brand">
          <text class="brand__name">旅伴</text>
          <text class="brand__en">LVBAN</text>
        </view>
        <view class="hero__actions">
          <view class="icon-btn" @tap="goCity">
            <lb-icon name="search" :size="34" color="#4B453D" />
          </view>
          <view class="icon-btn" @tap="goMine">
            <lb-icon name="message" :size="34" color="#4B453D" />
            <view v-if="appStore.unread" class="icon-btn__dot" />
          </view>
        </view>
      </view>

      <view class="hero__date">
        <view class="hero__date-line" />
        <text>{{ dateLabel }} · {{ weekday }}</text>
      </view>

      <view class="hero__title">
        <text class="hero__line">在</text>
        <text class="hero__city" @tap="goCity">{{ appStore.city }}</text>
        <text class="hero__line">，</text>
        <text class="hero__line hero__line--block">找一位懂城的人</text>
      </view>
      <text class="hero__sub">本地人带你走进巷子深处，不走游客路线</text>

      <view class="search" @tap="goSearch">
        <lb-icon name="search" :size="30" color="#8C847A" />
        <text class="search__text">搜城市、玩法、地陪</text>
        <view class="search__city" @tap.stop="goCity">
          <lb-icon name="location" :size="20" color="var(--brand-primary)" />
          <text>{{ appStore.city }}</text>
        </view>
      </view>

      <view class="cities">
        <lb-hscroll class="cities__scroll" gap="14rpx" padding="0 32rpx 4rpx 0">
          <view
            v-for="city in hotCities"
            :key="city.name"
            class="city-chip"
            :class="{ 'is-active': city.name === appStore.city }"
            @tap="pickCity(city.name)"
          >
            {{ city.name }}
          </view>
        </lb-hscroll>
      </view>
    </view>

    <view v-if="appStore.locTipVisible" class="loc-tip">
      <lb-icon name="location" :size="30" color="var(--brand-primary)" />
      <text class="loc-tip__text">未开启定位，先为你展示{{ appStore.city }}的内容</text>
      <text class="loc-tip__action" @tap="goCity">切换</text>
      <view class="loc-tip__close" @tap="closeLocTip">
        <lb-icon name="close" :size="24" color="#B7AFA4" />
      </view>
    </view>

    <view class="section">
      <lb-section-head title="本地玩法" :sub="`${appStore.city} · 由本地人带路`" />
      <lb-hscroll class="hscroll">
        <lb-goods-card
          v-for="item in cityGoods"
          :key="item.id"
          :goods="item"
          layout="grid"
          @tap="goGoods(item.id)"
        />
      </lb-hscroll>
      <lb-empty
        v-if="!cityGoods.length"
        icon="bag"
        title="这个城市还没有上线的玩法"
        desc="换个城市看看，或者稍后再来"
        action="切换城市"
        @action="goCity"
      />
    </view>

    <view class="section">
      <lb-section-head title="值得认识的人" sub="认证地陪 · 实名与资质审核" />
      <lb-hscroll class="hscroll">
        <view v-for="guide in cityGuides" :key="guide.id" class="guide-card">
          <view class="guide-card__top">
            <lb-avatar :src="guide.avatar" :name="guide.name" :size="88" />
            <view class="guide-card__info">
              <view class="guide-card__name-row">
                <text class="guide-card__name">{{ guide.name }}</text>
                <lb-icon name="shield" :size="22" color="var(--brand-primary)" />
              </view>
              <view class="guide-card__rating">
                <lb-icon name="star-fill" :size="20" color="#DFA54C" />
                <text class="guide-card__score">{{ guide.rating }}</text>
                <text class="guide-card__reviews">{{ guide.reviews }} 条评价</text>
              </view>
            </view>
          </view>
          <text class="guide-card__slogan">{{ guide.slogan }}</text>
          <view class="guide-card__tags">
            <text v-for="tag in guide.tags" :key="tag" class="guide-card__tag">{{ tag }}</text>
          </view>
          <view class="guide-card__foot">
            <text class="guide-card__city">{{ guide.city }}</text>
            <text class="guide-card__orders">服务 {{ guide.orders }} 单</text>
          </view>
        </view>
      </lb-hscroll>
    </view>

    <view class="section">
      <lb-section-head :title="`此刻的${appStore.city}`" sub="来自社区的真实旅行片段" more="去社区" @more="goCommunity" />
      <view class="post-list">
        <lb-post-card
          v-for="post in cityPosts"
          :key="post.id"
          :post="post"
          compact
          @tap="goPost(post.id)"
          @like="likePost"
          @comment="goPost(post.id)"
          @goods="goGoods"
        />
      </view>
    </view>

    <view class="footnote">
      <view class="footnote__line" />
      <text>旅伴 · 和本地人一起旅行</text>
      <view class="footnote__line" />
    </view>
  </view>
</template>

<script setup>
import { computed } from 'vue'
import { onShow, onPullDownRefresh } from '@dcloudio/uni-app'
import {
  appStore,
  themeVars,
  setCity,
  closeLocTip,
  detectLocation
} from '@/store/app'
import { citiesStore, guidesStore, loadCatalog } from '@/store/catalog'
import { goodsStore, loadGoods } from '@/store/goods'
import { communityStore, toggleLike, loadPosts } from '@/store/community'
import { userStore } from '@/store/user'

const dateLabel = computed(() => {
  const d = new Date()
  return `${d.getMonth() + 1} 月 ${d.getDate()} 日`
})

const weekday = computed(() => ['周日', '周一', '周二', '周三', '周四', '周五', '周六'][new Date().getDay()])

const hotCities = computed(() => citiesStore.list.filter((item) => item.hot))

const cityGoods = computed(() => {
  const list = goodsStore.list.filter(
    (item) => item.online && (item.region || []).includes(appStore.city)
  )
  return list.length ? list : goodsStore.list.filter((item) => item.online)
})

const cityGuides = computed(() => {
  const list = guidesStore.list.filter((item) => item.city === appStore.city)
  return list.length ? list : guidesStore.list
})

const cityPosts = computed(() => {
  const list = communityStore.posts.filter((item) => item.city === appStore.city)
  return (list.length ? list : communityStore.posts).slice(0, 2)
})

let locatedOnce = false

onShow(() => {
  if (!citiesStore.list.length) loadCatalog().catch(() => {})
  if (!goodsStore.list.length) loadGoods().catch(() => {})
  if (!communityStore.posts.length) loadPosts().catch(() => {})
  if (locatedOnce) return
  locatedOnce = true
  detectLocation()
})

onPullDownRefresh(async () => {
  await Promise.allSettled([loadCatalog(), loadGoods(), loadPosts()])
  uni.stopPullDownRefresh()
  uni.showToast({ title: '已刷新', icon: 'none' })
})

function pickCity(name) {
  setCity(name)
}

async function likePost(post) {
  if (!userStore.loggedIn) {
    uni.navigateTo({ url: '/pages/login/index' })
    return
  }
  try {
    await toggleLike(post.id)
  } catch (err) {
    uni.showToast({ title: err.message, icon: 'none' })
  }
}

function goSearch() {
  uni.navigateTo({ url: '/pages/search/index' })
}

function goCity() {
  uni.navigateTo({ url: '/pages/city/index' })
}

function goGoods(id) {
  uni.navigateTo({ url: `/pages/goods/detail?id=${id}` })
}

function goPost(id) {
  uni.navigateTo({ url: `/pages/community/detail?id=${id}` })
}

function goCommunity() {
  uni.switchTab({ url: '/pages/community/index' })
}

function goMine() {
  uni.switchTab({ url: '/pages/mine/index' })
}
</script>

<style lang="scss" scoped>
.page {
  padding-bottom: 48rpx;
  background: $color-bg;
}

.hero {
  position: relative;
  padding: calc(var(--status-bar-height) + 24rpx) 32rpx 0;
  background: radial-gradient(circle at 92% -10%, var(--brand-soft, #fdeee8) 0%, rgba(255, 255, 255, 0) 58%),
    $color-bg;
  overflow: hidden;

  &::after {
    content: '';
    position: absolute;
    right: -80rpx;
    top: 120rpx;
    width: 300rpx;
    height: 300rpx;
    border-radius: 50%;
    border: 1rpx solid rgba(232, 96, 60, 0.12);
    pointer-events: none;
  }

  &__top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    position: relative;
    z-index: 2;
  }

  &__actions {
    display: flex;
    align-items: center;
    gap: 14rpx;
  }

  &__date {
    display: flex;
    align-items: center;
    gap: 12rpx;
    margin-top: 46rpx;
    font-size: 21rpx;
    letter-spacing: 3rpx;
    color: $color-muted;
  }

  &__date-line {
    width: 36rpx;
    height: 2rpx;
    background: var(--brand-primary);
    opacity: 0.6;
  }

  &__title {
    margin-top: 16rpx;
    font-size: 62rpx;
    line-height: 1.24;
    font-weight: 800;
    letter-spacing: 1rpx;
    color: $color-ink;
  }

  &__line--block {
    display: block;
  }

  &__city {
    position: relative;
    z-index: 0;
    color: var(--brand-primary);
    margin: 0 4rpx;

    &::after {
      content: '';
      position: absolute;
      left: 0;
      right: 0;
      bottom: 4rpx;
      height: 12rpx;
      border-radius: $radius-pill;
      background: var(--brand-tint, #f8d5c7);
      opacity: 0.75;
      z-index: -1;
    }
  }

  &__sub {
    display: block;
    margin-top: 18rpx;
    font-size: 24rpx;
    color: $color-muted;
    letter-spacing: 0.5rpx;
  }
}

.brand {
  display: flex;
  align-items: baseline;
  gap: 10rpx;

  &__name {
    font-size: 36rpx;
    font-weight: 800;
    letter-spacing: 4rpx;
    color: $color-ink;
  }

  &__en {
    font-size: 16rpx;
    letter-spacing: 3rpx;
    color: $color-faint;
  }
}

.icon-btn {
  position: relative;
  width: 68rpx;
  height: 68rpx;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.72);
  border: 1rpx solid rgba(255, 255, 255, 0.9);
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 8rpx 24rpx rgba(72, 52, 34, 0.06);

  &__dot {
    position: absolute;
    top: 14rpx;
    right: 16rpx;
    width: 12rpx;
    height: 12rpx;
    border-radius: 50%;
    background: var(--brand-primary);
    border: 2rpx solid #fff;
  }
}

.search {
  display: flex;
  align-items: center;
  gap: 14rpx;
  height: 92rpx;
  margin-top: 32rpx;
  padding: 0 16rpx 0 28rpx;
  border-radius: $radius-pill;
  background: $color-surface;
  box-shadow: 0 14rpx 40rpx rgba(72, 52, 34, 0.07);

  &__text {
    flex: 1;
    font-size: 26rpx;
    color: $color-faint;
  }

  &__city {
    display: flex;
    align-items: center;
    gap: 4rpx;
    height: 60rpx;
    padding: 0 20rpx;
    border-radius: $radius-pill;
    background: var(--brand-soft, #fdeee8);
    color: var(--brand-primary);
    font-size: 23rpx;
    font-weight: 500;
  }
}

.cities {
  margin-top: 24rpx;

  &__scroll {
    width: calc(100% + 32rpx);
  }
}

.city-chip {
  flex-shrink: 0;
  height: 56rpx;
  padding: 0 24rpx;
  border-radius: $radius-pill;
  background: rgba(255, 255, 255, 0.6);
  border: 1rpx solid rgba(226, 217, 206, 0.7);
  font-size: 23rpx;
  line-height: 54rpx;
  color: $color-muted;

  &.is-active {
    background: var(--brand-primary);
    border-color: var(--brand-primary);
    color: #fff;
    font-weight: 600;
    box-shadow: 0 8rpx 20rpx var(--brand-shadow, rgba(200, 74, 42, 0.2));
  }
}

.loc-tip {
  display: flex;
  align-items: center;
  gap: 10rpx;
  margin: 24rpx 32rpx 0;
  padding: 18rpx 20rpx;
  border-radius: $radius-md;
  background: var(--brand-soft, #fdeee8);

  &__text {
    flex: 1;
    font-size: 22rpx;
    color: $color-ink-2;
  }

  &__action {
    font-size: 22rpx;
    font-weight: 600;
    color: var(--brand-primary);
  }

  &__close {
    padding: 4rpx;
  }
}

.section {
  margin-top: 44rpx;
  padding: 0 32rpx;
}

.hscroll {
  margin: 22rpx -32rpx 0;
  width: calc(100% + 64rpx);
}

.guide-card {
  width: 348rpx;
  flex-shrink: 0;
  padding: 24rpx;
  border-radius: $radius-lg;
  background: $color-surface;
  box-shadow: $shadow-card;

  &__top {
    display: flex;
    align-items: center;
    gap: 16rpx;
  }

  &__info {
    flex: 1;
    min-width: 0;
  }

  &__name-row {
    display: flex;
    align-items: center;
    gap: 6rpx;
  }

  &__name {
    font-size: 28rpx;
    font-weight: 700;
    color: $color-ink;
  }

  &__rating {
    display: flex;
    align-items: center;
    gap: 4rpx;
    margin-top: 4rpx;
  }

  &__score {
    font-size: 23rpx;
    font-weight: 700;
    color: #9a6a1c;
  }

  &__reviews {
    font-size: 19rpx;
    color: $color-faint;
  }

  &__slogan {
    display: -webkit-box;
    -webkit-box-orient: vertical;
    -webkit-line-clamp: 2;
    overflow: hidden;
    margin-top: 16rpx;
    font-size: 22rpx;
    line-height: 1.6;
    color: $color-muted;
    min-height: 70rpx;
  }

  &__tags {
    display: flex;
    flex-wrap: wrap;
    gap: 8rpx;
    margin-top: 12rpx;
  }

  &__tag {
    font-size: 19rpx;
    color: $color-ink-2;
    background: $color-surface-alt;
    border-radius: $radius-pill;
    padding: 6rpx 12rpx;
  }

  &__foot {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-top: 16rpx;
    padding-top: 14rpx;
    border-top: 1rpx solid $color-line;
    font-size: 20rpx;
    color: $color-faint;
  }

  &__city {
    color: var(--brand-primary);
    font-weight: 500;
  }
}

.post-list {
  display: flex;
  flex-direction: column;
  gap: 22rpx;
  margin-top: 22rpx;
}

.footnote {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 14rpx;
  margin-top: 56rpx;
  font-size: 20rpx;
  letter-spacing: 2rpx;
  color: $color-faint;

  &__line {
    width: 48rpx;
    height: 1rpx;
    background: $color-line-strong;
  }
}
</style>
