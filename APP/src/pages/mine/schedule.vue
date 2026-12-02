<template>
  <view class="page" :style="themeVars">
    <view class="tip">
      <lb-icon name="clock" :size="28" color="#D99A2B" />
      <text>关闭某天后，游客当天将无法预约你的服务。默认全部可服务。</text>
    </view>

    <view class="list">
      <view v-for="day in days" :key="day.date" class="day" :class="{ 'is-closed': day.status === 'closed' }">
        <view class="day__date">
          <text class="day__main">{{ day.label }}</text>
          <text class="day__week">周{{ day.week }}</text>
        </view>
        <view class="day__state">
          <text :class="day.status === 'closed' ? 'is-off' : 'is-on'">
            {{ day.status === 'closed' ? '休息' : '可服务' }}
          </text>
        </view>
        <switch
          :checked="day.status === 'open'"
          color="#E8603C"
          :disabled="day.locked"
          @change="toggle(day, $event)"
        />
      </view>
    </view>

    <view class="bottom-space" />
  </view>
</template>

<script setup>
import { ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { themeVars } from '@/store/app'
import { get, post } from '@/utils/request'
import { toast } from '@/utils/format'

const WEEK = ['日', '一', '二', '三', '四', '五', '六']
const days = ref([])
const guideId = ref('')

function dateKey(date) {
  return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')}`
}

function buildDays() {
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  return Array.from({ length: 14 }).map((_, index) => {
    const date = new Date(today.getTime() + index * 86400000)
    return {
      date: dateKey(date),
      label: `${date.getMonth() + 1} 月 ${date.getDate()} 日`,
      week: WEEK[date.getDay()],
      status: 'open',
      // 今天已被占用的档期不允许随意关闭（避免与进行中订单冲突）
      locked: index === 0
    }
  })
}

onLoad(async () => {
  try {
    const me = await get('/api/auth/me')
    guideId.value = me.guideId || ''
  } catch (error) {
    toast(error.message)
  }
  if (!guideId.value) {
    toast('请先切换为地陪视角')
    setTimeout(() => uni.navigateBack(), 800)
    return
  }

  const list = buildDays()
  try {
    const rows = await get(`/api/guides/${guideId.value}/schedules`)
    const map = new Map((Array.isArray(rows) ? rows : []).map((item) => [item.date, item.status]))
    list.forEach((day) => {
      if (map.has(day.date)) day.status = map.get(day.date)
    })
  } catch (error) {
    toast(error.message)
  }
  days.value = list
})

async function toggle(day, event) {
  if (day.locked) return
  const previous = day.status
  const next = event.detail.value ? 'open' : 'closed'
  if (previous === next) return
  day.status = next
  try {
    await post('/api/guides/schedules', { date: day.date, status: next })
    toast(next === 'open' ? `${day.label} 已设为可服务` : `${day.label} 已设为休息`)
  } catch (error) {
    day.status = previous
    toast(error.message)
  }
}
</script>

<style lang="scss" scoped>
.page {
  padding: 24rpx 32rpx 0;
}

.tip {
  display: flex;
  align-items: flex-start;
  gap: 10rpx;
  padding: 20rpx;
  border-radius: $radius-md;
  background: #fdf6e9;
  font-size: 21rpx;
  line-height: 1.6;
  color: #8a6425;
}

.list {
  margin-top: 20rpx;
  padding: 4rpx 24rpx;
  border-radius: $radius-lg;
  background: $color-surface;
  box-shadow: $shadow-card;
}

.day {
  display: flex;
  align-items: center;
  gap: 16rpx;
  padding: 24rpx 0;
  border-bottom: 1rpx solid $color-line;

  &:last-child {
    border-bottom: none;
  }

  &.is-closed {
    opacity: 0.75;
  }

  &__date {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 4rpx;
  }

  &__main {
    font-size: 26rpx;
    font-weight: 600;
    color: $color-ink;
  }

  &__week {
    font-size: 19rpx;
    color: $color-faint;
  }

  &__state {
    font-size: 21rpx;

    .is-on {
      color: $color-success;
    }

    .is-off {
      color: $color-faint;
    }
  }
}

.bottom-space {
  height: 50rpx;
}
</style>
