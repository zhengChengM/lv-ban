<template>
  <view class="page" :style="themeVars">
    <view class="head">
      <text class="head__title">我的收藏</text>
      <text class="head__desc">共 {{ list.length }} 个服务</text>
    </view>

    <view v-if="list.length" class="list">
      <view v-for="item in list" :key="item.id" class="item" @tap="open(item.id)">
        <image class="item__cover" :src="item.cover" mode="aspectFill" />
        <view class="item__body">
          <text class="item__title">{{ item.title }}</text>
          <view class="item__tags">
            <lb-tag v-for="tag in item.tags.slice(0, 2)" :key="tag" type="outline" size="sm">{{ tag }}</lb-tag>
          </view>
          <view class="item__foot">
            <text class="item__price">¥{{ item.price }}<text class="item__unit">{{ item.unit }}</text></text>
            <text class="item__sold">已售 {{ item.sold }}</text>
          </view>
        </view>
      </view>
    </view>

    <lb-empty
      v-else
      icon="heart"
      title="还没有收藏"
      desc="在服务详情页点击收藏，方便下次快速找到"
    />

    <view class="bottom-space" />
  </view>
</template>

<script setup>
import { ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { themeVars } from '@/store/app'
import { get } from '@/utils/request'
import { toast } from '@/utils/format'

const list = ref([])

onShow(async () => {
  try {
    const data = await get('/api/favorites')
    list.value = Array.isArray(data) ? data : []
  } catch (error) {
    toast(error.message)
  }
})

function open(id) {
  uni.navigateTo({ url: `/pages/goods/detail?id=${id}` })
}
</script>

<style lang="scss" scoped>
.page {
  padding: 24rpx 32rpx 0;
}

.head {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  margin-bottom: 20rpx;

  &__title {
    font-size: 34rpx;
    font-weight: 800;
    color: $color-ink;
  }

  &__desc {
    font-size: 20rpx;
    color: $color-faint;
  }
}

.list {
  display: flex;
  flex-direction: column;
  gap: 16rpx;
}

.item {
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

  &__tags {
    display: flex;
    gap: 8rpx;
    flex-wrap: wrap;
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
