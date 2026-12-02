<template>
  <view class="page" :style="themeVars">
    <view class="card">
      <text class="card__title">账号信息</text>
      <lb-cell title="登录手机号" :value="maskedPhone" />
      <lb-cell title="账号状态" :value="userStore.loggedIn ? '正常使用中' : '未登录'" />
    </view>

    <view class="card">
      <text class="card__title">账号安全</text>
      <lb-cell title="更换手机号" value="需验证原手机号" @tap="changePhone" />
      <lb-cell title="登录方式" value="手机号验证码免密登录" @tap="tipPassword" />
    </view>

    <view class="card">
      <text class="card__title">隐私设置</text>
      <view class="switch-row">
        <view class="switch-row__text">
          <text class="switch-row__title">个性化推荐</text>
          <text class="switch-row__desc">根据浏览记录推荐城市与服务</text>
        </view>
        <switch :checked="privacy.personalized" color="#E8603C" @change="togglePersonalized" />
      </view>
      <view class="switch-row">
        <view class="switch-row__text">
          <text class="switch-row__title">位置信息</text>
          <text class="switch-row__desc">用于推荐附近城市，关闭后按手动选择城市展示</text>
        </view>
        <switch :checked="privacy.location" color="#E8603C" @change="toggleLocation" />
      </view>
    </view>

    <view class="card">
      <text class="card__title">协议与政策</text>
      <lb-cell title="用户协议" @tap="showDoc('用户协议')" />
      <lb-cell title="隐私政策" @tap="showDoc('隐私政策')" />
      <lb-cell title="注销账号" @tap="deactivate" />
    </view>

    <text class="foot">旅伴 LVBAN · v1.0.0</text>
  </view>
</template>

<script setup>
import { computed, reactive } from 'vue'
import { themeVars } from '@/store/app'
import { userStore, profile } from '@/store/user'
import { maskPhone, toast, confirm } from '@/utils/format'

const PRIVACY_KEY = 'lvban_privacy'

const saved = uni.getStorageSync(PRIVACY_KEY) || {}

const privacy = reactive({
  personalized: saved.personalized !== false,
  location: saved.location !== false
})

const maskedPhone = computed(() => (profile.value?.phone ? maskPhone(profile.value.phone) : '未绑定'))

function persist() {
  uni.setStorageSync(PRIVACY_KEY, { ...privacy })
}

function togglePersonalized(event) {
  privacy.personalized = event.detail.value
  persist()
  toast(privacy.personalized ? '已开启个性化推荐' : '已关闭个性化推荐')
}

function toggleLocation(event) {
  privacy.location = event.detail.value
  persist()
  toast(privacy.location ? '已允许使用位置信息' : '已关闭位置信息')
}

function changePhone() {
  toast('更换手机号需验证原手机号，演示环境暂未开放')
}

function tipPassword() {
  toast('当前为手机号验证码登录，无需单独设置密码')
}

function showDoc(name) {
  uni.showModal({
    title: name,
    content: `演示环境暂未提供完整的《${name}》文本。正式上线时会在此展示完整条款，并记录你的确认时间。`,
    showCancel: false,
    confirmText: '我知道了',
    confirmColor: '#E8603C'
  })
}

async function deactivate() {
  if (!userStore.loggedIn) {
    toast('请先登录')
    return
  }
  const ok = await confirm('注销后订单、钱包与评价记录将无法恢复，需联系客服人工处理。', '确认申请注销账号？')
  if (ok) toast('注销申请已记录，客服将在 1-2 个工作日内联系你')
}
</script>

<style lang="scss" scoped>
.page {
  padding: 24rpx 32rpx 40rpx;
}

.card {
  margin-bottom: 22rpx;
  padding: 8rpx 24rpx;
  border-radius: $radius-lg;
  background: $color-surface;
  box-shadow: $shadow-card;

  &__title {
    display: block;
    padding: 22rpx 0 8rpx;
    font-size: 21rpx;
    color: $color-faint;
    letter-spacing: 1rpx;
  }
}

.switch-row {
  display: flex;
  align-items: center;
  gap: 20rpx;
  padding: 24rpx 0;
  border-bottom: 1rpx solid $color-line;

  &:last-child {
    border-bottom: none;
  }

  &__text {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 6rpx;
  }

  &__title {
    font-size: 26rpx;
    color: $color-ink;
  }

  &__desc {
    font-size: 20rpx;
    line-height: 1.5;
    color: $color-faint;
  }
}

.foot {
  display: block;
  margin-top: 12rpx;
  text-align: center;
  font-size: 19rpx;
  color: $color-faint;
}
</style>
