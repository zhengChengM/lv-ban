<template>
  <view class="page" :style="themeVars">
    <view class="card">
      <view class="card__title">意见反馈</view>
      <textarea
        v-model="content"
        class="input-area"
        maxlength="300"
        placeholder="遇到问题或有更好的建议？告诉我们，客服会尽快回复"
      />
      <view class="field">
        <text class="field__label">联系方式</text>
        <input v-model="contact" class="field__input" placeholder="手机号 / 微信，选填" />
      </view>
      <lb-button block :loading="submitting" @tap="submit">提交反馈</lb-button>
      <text class="card__hint">我们会在 1 个工作日内通过站内信回复你</text>
    </view>

    <view class="section-head">
      <text class="section-head__title">历史反馈</text>
      <text class="section-head__count">{{ list.length }} 条</text>
    </view>

    <view v-if="list.length" class="list">
      <view v-for="item in list" :key="item.id" class="ticket">
        <view class="ticket__head">
          <text class="ticket__time">{{ item.createdAt }}</text>
          <lb-tag :type="item.status === 'replied' ? 'soft' : 'outline'" size="sm">
            {{ item.status === 'replied' ? '已回复' : '待处理' }}
          </lb-tag>
        </view>
        <text class="ticket__content">{{ item.content }}</text>
        <view v-if="item.reply" class="ticket__reply">
          <text class="ticket__reply-label">客服回复</text>
          <text class="ticket__reply-text">{{ item.reply }}</text>
        </view>
      </view>
    </view>

    <lb-empty v-else-if="loaded" icon="message" title="还没有反馈记录" desc="提交后客服会在这里回复你" />

    <view class="bottom-space" />
  </view>
</template>

<script setup>
import { ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { themeVars } from '@/store/app'
import { profile, userStore } from '@/store/user'
import { get, post } from '@/utils/request'
import { toast } from '@/utils/format'

const content = ref('')
const contact = ref('')
const submitting = ref(false)
const loaded = ref(false)
const list = ref([])

onShow(load)

async function load() {
  if (!userStore.loggedIn) return
  try {
    const data = await get('/api/feedback/mine')
    list.value = Array.isArray(data) ? data : []
  } catch (error) {
    toast(error.message)
  } finally {
    loaded.value = true
  }
}

async function submit() {
  if (!userStore.loggedIn) {
    uni.navigateTo({ url: '/pages/login/index' })
    return
  }
  const text = content.value.trim()
  if (!text) {
    toast('请填写反馈内容')
    return
  }
  if (submitting.value) return
  submitting.value = true
  try {
    const item = await post('/api/feedback', { content: text, contact: contact.value.trim() || profile.phone })
    list.value.unshift(item)
    content.value = ''
    contact.value = ''
    toast('已提交，客服会尽快回复')
  } catch (error) {
    toast(error.message)
  } finally {
    submitting.value = false
  }
}
</script>

<style lang="scss" scoped>
.page {
  padding: 24rpx 32rpx 0;
}

.card {
  padding: 28rpx;
  border-radius: $radius-lg;
  background: $color-surface;
  box-shadow: $shadow-card;
  display: flex;
  flex-direction: column;
  gap: 20rpx;

  &__title {
    font-size: 28rpx;
    font-weight: 700;
    color: $color-ink;
  }

  &__hint {
    font-size: 19rpx;
    color: $color-faint;
    text-align: center;
  }
}

.input-area {
  width: 100%;
  min-height: 220rpx;
  padding: 20rpx;
  border-radius: $radius-md;
  background: $color-surface-alt;
  border: 1rpx solid $color-line;
  font-size: 25rpx;
  line-height: 1.6;
  box-sizing: border-box;
}

.field {
  display: flex;
  align-items: center;
  gap: 18rpx;
  padding: 0 20rpx;
  height: 84rpx;
  border-radius: $radius-md;
  background: $color-surface-alt;

  &__label {
    font-size: 23rpx;
    color: $color-muted;
    flex-shrink: 0;
  }

  &__input {
    flex: 1;
    font-size: 24rpx;
    color: $color-ink;
  }
}

.section-head {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  margin: 28rpx 4rpx 16rpx;

  &__title {
    font-size: 28rpx;
    font-weight: 700;
    color: $color-ink;
  }

  &__count {
    font-size: 20rpx;
    color: $color-faint;
  }
}

.list {
  display: flex;
  flex-direction: column;
  gap: 16rpx;
}

.ticket {
  padding: 24rpx;
  border-radius: $radius-lg;
  background: $color-surface;
  box-shadow: $shadow-card;
  display: flex;
  flex-direction: column;
  gap: 12rpx;

  &__head {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  &__time {
    font-size: 20rpx;
    color: $color-faint;
  }

  &__content {
    font-size: 25rpx;
    line-height: 1.6;
    color: $color-ink;
  }

  &__reply {
    padding: 16rpx 18rpx;
    border-radius: $radius-sm;
    background: var(--brand-soft, #fdeee8);
    display: flex;
    flex-direction: column;
    gap: 6rpx;
  }

  &__reply-label {
    font-size: 19rpx;
    font-weight: 600;
    color: var(--brand-primary);
  }

  &__reply-text {
    font-size: 23rpx;
    line-height: 1.6;
    color: $color-ink-2;
  }
}

.bottom-space {
  height: 40rpx;
}
</style>
