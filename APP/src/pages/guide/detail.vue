<template>
  <view class="page" :style="themeVars">
    <view class="head">
      <view class="head__nav" :style="{ paddingTop: 'var(--status-bar-height)' }">
        <view class="nav-btn" @tap="back">
          <lb-icon name="chevron-left" :size="38" color="#4B453D" />
        </view>
        <text class="head__nav-title">地陪主页</text>
        <view class="nav-btn" />
      </view>

      <view v-if="guide" class="profile">
        <lb-avatar :src="guide.avatar" :name="guide.name" :size="150" />
        <view class="profile__info">
          <view class="profile__name-row">
            <text class="profile__name">{{ guide.name }}</text>
            <lb-tag v-if="guide.verified" type="soft" size="sm">认证地陪</lb-tag>
          </view>
          <view class="profile__meta">
            <lb-icon name="star-fill" :size="22" color="#DFA54C" />
            <text class="profile__score">{{ guide.rating }}</text>
            <text class="profile__dot">·</text>
            <text>{{ guide.reviews }} 条评价</text>
            <text class="profile__dot">·</text>
            <text>{{ guide.years }} 年经验</text>
          </view>
          <view class="profile__meta">
            <lb-icon name="location" :size="22" color="#8C847A" />
            <text>{{ guide.city }} · 已服务 {{ guide.orders }} 单</text>
          </view>
        </view>
      </view>

      <text v-if="guide" class="slogan">{{ guide.slogan }}</text>

      <view v-if="guide && guide.tags.length" class="tags">
        <lb-tag v-for="tag in guide.tags" :key="tag" type="outline">{{ tag }}</lb-tag>
      </view>
    </view>

    <view class="section">
      <lb-section-head title="TA 的服务" :sub="`${goods.length} 个`" />
      <view v-if="goods.length" class="goods-list">
        <view v-for="item in goods" :key="item.id" class="goods" @tap="openGoods(item.id)">
          <image class="goods__cover" :src="item.cover" mode="aspectFill" />
          <view class="goods__body">
            <text class="goods__title">{{ item.title }}</text>
            <view class="goods__meta">
              <text class="goods__type">{{ item.type }}</text>
              <text class="goods__duration">{{ item.duration }}</text>
            </view>
            <view class="goods__foot">
              <text class="goods__price">¥{{ item.price }}<text class="goods__unit">{{ item.unit }}</text></text>
              <text class="goods__sold">已售 {{ item.sold }}</text>
            </view>
          </view>
        </view>
      </view>
      <lb-empty v-else icon="bag" title="暂无在售服务" desc="这位地陪还在准备新的路线，稍后再来看看" />
    </view>

    <view class="bottom-space" />
  </view>
</template>

<script setup>
import { ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { themeVars } from '@/store/app'
import { get } from '@/utils/request'
import { toast } from '@/utils/format'

const guide = ref(null)
const goods = ref([])

onLoad(async (options) => {
  const id = options.id
  if (!id) {
    toast('地陪不存在')
    return
  }
  try {
    guide.value = await get(`/api/guides/${id}`)
  } catch (error) {
    toast(error.message)
  }
  try {
    const data = await get('/api/goods', { guideId: id, pageSize: 50 })
    goods.value = Array.isArray(data?.list) ? data.list : []
  } catch (error) {
    goods.value = []
  }
})

function openGoods(id) {
  uni.navigateTo({ url: `/pages/goods/detail?id=${id}` })
}

function back() {
  uni.navigateBack()
}
</script>

<style lang="scss" scoped>
.page {
  padding-bottom: 20rpx;
}

.head {
  padding: 0 32rpx 30rpx;
  background: linear-gradient(170deg, var(--brand-soft, #fdeee8) 0%, rgba(247, 243, 237, 0) 100%);

  &__nav {
    display: flex;
    align-items: center;
    justify-content: space-between;
    height: 88rpx;
  }

  &__nav-title {
    font-size: 28rpx;
    font-weight: 600;
    color: $color-ink;
  }
}

.nav-btn {
  width: 60rpx;
  height: 60rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.profile {
  display: flex;
  gap: 24rpx;
  margin-top: 16rpx;

  &__info {
    flex: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 10rpx;
    justify-content: center;
  }

  &__name-row {
    display: flex;
    align-items: center;
    gap: 14rpx;
  }

  &__name {
    font-size: 38rpx;
    font-weight: 800;
    color: $color-ink;
  }

  &__meta {
    display: flex;
    align-items: center;
    gap: 6rpx;
    font-size: 21rpx;
    color: $color-muted;
  }

  &__score {
    font-weight: 700;
    color: $color-ink;
  }

  &__dot {
    color: $color-faint;
  }
}

.slogan {
  display: block;
  margin-top: 24rpx;
  font-size: 23rpx;
  line-height: 1.7;
  color: $color-ink-2;
}

.tags {
  display: flex;
  flex-wrap: wrap;
  gap: 12rpx;
  margin-top: 20rpx;
}

.section {
  padding: 0 32rpx;
  margin-top: 10rpx;
}

.goods-list {
  margin-top: 18rpx;
  display: flex;
  flex-direction: column;
  gap: 16rpx;
}

.goods {
  display: flex;
  gap: 18rpx;
  padding: 18rpx;
  border-radius: $radius-lg;
  background: $color-surface;
  box-shadow: $shadow-card;

  &__cover {
    width: 190rpx;
    height: 146rpx;
    border-radius: $radius-md;
    background: $color-surface-alt;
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
    font-size: 25rpx;
    font-weight: 600;
    color: $color-ink;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
  }

  &__meta {
    display: flex;
    align-items: center;
    gap: 14rpx;
    font-size: 20rpx;
    color: $color-faint;
  }

  &__type {
    padding: 3rpx 14rpx;
    border-radius: $radius-pill;
    background: var(--brand-soft, #fdeee8);
    color: var(--brand-primary);
  }

  &__foot {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    margin-top: auto;
  }

  &__price {
    font-size: 30rpx;
    font-weight: 800;
    color: var(--brand-primary);
  }

  &__unit {
    font-size: 19rpx;
    font-weight: 400;
    color: $color-faint;
  }

  &__sold {
    font-size: 19rpx;
    color: $color-faint;
  }
}

.bottom-space {
  height: 50rpx;
}
</style>
