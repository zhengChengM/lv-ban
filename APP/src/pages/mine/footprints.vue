<template>
  <view class="page" :style="themeVars">
    <view class="head">
      <view class="head__body">
        <text class="head__title">浏览足迹</text>
        <text class="head__desc">最近看过的 {{ list.length }} 个服务</text>
      </view>
      <text v-if="list.length" class="head__clear" @tap="clearAll">清空</text>
    </view>

    <view v-if="list.length" class="list">
      <view v-for="item in list" :key="item.id" class="item" @tap="open(item.id)">
        <image class="item__cover" :src="item.cover" mode="aspectFill" />
        <view class="item__body">
          <text class="item__title">{{ item.title }}</text>
          <view class="item__tags">
            <lb-tag v-for="tag in (item.tags || []).slice(0, 2)" :key="tag" type="outline" size="sm">{{ tag }}</lb-tag>
          </view>
          <view class="item__foot">
            <text class="item__price">¥{{ item.price }}<text class="item__unit">{{ item.unit }}</text></text>
            <text class="item__time">{{ String(item.viewedAt || '').slice(5, 16) }} 浏览</text>
          </view>
        </view>
      </view>
    </view>

    <lb-empty
      v-else-if="loaded"
      icon="compass"
      title="还没有浏览记录"
      desc="看过的服务会出现在这里，方便随时回看"
    />

    <view class="bottom-space" />
  </view>
</template>

<script setup>
import { ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { themeVars } from '@/store/app'
import { get, request } from '@/utils/request'
import { confirm, toast } from '@/utils/format'

const list = ref([])
const loaded = ref(false)

onShow(load)

async function load() {
  try {
    const data = await get('/api/footprints')
    list.value = Array.isArray(data) ? data : []
  } catch (error) {
    toast(error.message)
  } finally {
    loaded.value = true
  }
}

async function clearAll() {
  const ok = await confirm('清空后将不再保留浏览记录，确定继续吗？', '清空浏览足迹')
  if (!ok) return
  try {
    await request('/api/footprints', { method: 'DELETE' })
    list.value = []
    toast('已清空浏览足迹')
  } catch (error) {
    toast(error.message)
  }
}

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
  align-items: flex-end;
  justify-content: space-between;
  margin-bottom: 20rpx;

  &__body {
    display: flex;
    flex-direction: column;
    gap: 4rpx;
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

  &__clear {
    font-size: 22rpx;
    color: var(--brand-primary);
    padding: 8rpx 0;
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
    margin-top: auto;
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    gap: 12rpx;
  }

  &__price {
    font-size: 28rpx;
    font-weight: 700;
    color: var(--brand-primary);
  }

  &__unit {
    font-size: 19rpx;
    font-weight: 400;
    color: $color-muted;
  }

  &__time {
    font-size: 18rpx;
    color: $color-faint;
  }
}

.bottom-space {
  height: 40rpx;
}
</style>
