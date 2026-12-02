<template>
  <view class="page" :style="themeVars">
    <view class="avatar-card">
      <view class="avatar-wrap" @tap="chooseAvatar">
        <lb-avatar :src="avatar" :name="profile.name" :size="150" />
        <view class="avatar-wrap__edit">
          <lb-icon name="camera" :size="24" color="#FFFFFF" />
        </view>
      </view>
      <text class="avatar-card__tip">点击更换头像，支持相册或相机</text>
    </view>

    <view class="card">
      <view class="row">
        <text class="row__label">昵称</text>
        <input v-model="nickname" name="nickname" class="row__input" placeholder="起一个喜欢的名字" placeholder-class="ph" maxlength="16" />
      </view>
      <view class="row">
        <text class="row__label">性别</text>
        <picker :range="genders" :value="genderIndex" @change="onGenderChange">
          <view class="row__picker">
            <text>{{ gender }}</text>
            <lb-icon name="chevron-right" :size="22" color="#B7AFA4" />
          </view>
        </picker>
      </view>
      <view class="row">
        <text class="row__label">手机号</text>
        <text class="row__value">{{ maskPhone(profile.phone) }}</text>
      </view>
      <view class="row">
        <text class="row__label">身份</text>
        <view class="row__badge">
          <lb-icon :name="isGuide ? 'shield' : 'user'" :size="20" color="var(--brand-primary)" />
          <text>{{ profile.badge }}</text>
        </view>
      </view>
    </view>

    <view class="card">
      <view class="row" @tap="resetPhone">
        <text class="row__label">更换手机号</text>
        <lb-icon name="chevron-right" :size="22" color="#B7AFA4" />
      </view>
      <view class="row" @tap="showDoc">
        <text class="row__label">隐私与数据授权</text>
        <lb-icon name="chevron-right" :size="22" color="#B7AFA4" />
      </view>
      <view class="row" @tap="deactivate">
        <text class="row__label row__label--danger">注销账号</text>
        <lb-icon name="chevron-right" :size="22" color="#B7AFA4" />
      </view>
    </view>

    <view class="bottom-space" />

    <view class="footer">
      <lb-button block size="lg" @tap="save">保存修改</lb-button>
    </view>
  </view>
</template>

<script setup>
import { computed, ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { themeVars } from '@/store/app'
import { userStore, profile, isGuide, updateProfile } from '@/store/user'
import { assetUrl, upload } from '@/utils/request'
import { maskPhone, toast, confirm } from '@/utils/format'

const genders = ['女', '男', '保密']
const nickname = ref(profile.value.name)
const gender = ref(userStore.gender)
const avatar = ref(profile.value.avatar)
const genderIndex = computed(() => Math.max(0, genders.indexOf(gender.value)))

onLoad(() => {
  if (!userStore.loggedIn) {
    uni.redirectTo({ url: '/pages/login/index' })
  }
})

function onGenderChange(event) {
  gender.value = genders[Number(event.detail.value)]
}

function chooseAvatar() {
  uni.chooseImage({
    count: 1,
    sizeType: ['compressed'],
    sourceType: ['album', 'camera'],
    success: async (res) => {
      const path = res.tempFilePaths[0]
      avatar.value = path
      uni.showLoading({ title: '上传中…', mask: true })
      try {
        const data = await upload(path)
        avatar.value = assetUrl(data.url)
      } catch (err) {
        toast(err.message)
      } finally {
        uni.hideLoading()
      }
    }
  })
}

async function save() {
  if (!nickname.value.trim()) {
    toast('昵称不能为空')
    return
  }
  try {
    await updateProfile({ nickname: nickname.value.trim(), gender: gender.value, avatar: avatar.value })
    uni.showToast({ title: '资料已更新', icon: 'success' })
    setTimeout(() => uni.navigateBack(), 600)
  } catch (err) {
    toast(err.message)
  }
}

function resetPhone() {
  uni.showModal({
    title: '更换手机号',
    content: '为保障账号安全，更换手机号需完成原手机号验证与新号码验证。演示环境暂未开放。',
    showCancel: false,
    confirmText: '我知道了',
    confirmColor: '#E8603C'
  })
}

function showDoc() {
  uni.showModal({
    title: '隐私与数据授权',
    content: '手机号、身份证号等敏感信息均加密存储；真实号码仅在支付成功后经双方授权展示。你可以随时撤回授权。',
    showCancel: false,
    confirmText: '我知道了',
    confirmColor: '#E8603C'
  })
}

async function deactivate() {
  const ok = await confirm('注销后前台资料与内容将隐藏，订单与资金记录按法规留存。该操作不可撤销。', '注销账号')
  if (!ok) return
  const second = await confirm('请再次确认，是否立即提交注销申请？', '最后确认')
  if (!second) return
  uni.showModal({
    title: '已提交注销申请',
    content: '我们将在 24 小时内隐藏你的前台内容，并在法规留存期后清除数据。你可以联系客服撤回申请。',
    showCancel: false,
    confirmText: '好的',
    confirmColor: '#E8603C'
  })
}
</script>

<style lang="scss" scoped>
.page {
  padding: 24rpx 32rpx 0;
}

.avatar-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 44rpx 0 34rpx;
  border-radius: $radius-lg;
  background: linear-gradient(160deg, var(--brand-soft, #fdeee8) 0%, #ffffff 85%);
  box-shadow: $shadow-card;

  &__tip {
    margin-top: 18rpx;
    font-size: 20rpx;
    color: $color-faint;
  }
}

.avatar-wrap {
  position: relative;

  &__edit {
    position: absolute;
    right: 0;
    bottom: 0;
    width: 52rpx;
    height: 52rpx;
    border-radius: 50%;
    background: var(--brand-primary);
    border: 4rpx solid #fff;
    display: flex;
    align-items: center;
    justify-content: center;
  }
}

.card {
  margin-top: 22rpx;
  padding: 4rpx 26rpx;
  border-radius: $radius-lg;
  background: $color-surface;
  box-shadow: $shadow-card;
}

.row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 24rpx;
  min-height: 96rpx;
  border-bottom: 1rpx solid $color-line;

  &:last-child {
    border-bottom: none;
  }

  &__label {
    font-size: 25rpx;
    color: $color-ink-2;
    flex-shrink: 0;

    &--danger {
      color: $color-danger;
    }
  }

  &__input {
    flex: 1;
    text-align: right;
    font-size: 25rpx;
    color: $color-ink;
  }

  &__value {
    font-size: 25rpx;
    color: $color-muted;
    letter-spacing: 0.5rpx;
  }

  &__picker {
    display: flex;
    align-items: center;
    gap: 6rpx;
    font-size: 25rpx;
    color: $color-ink;
  }

  &__badge {
    display: flex;
    align-items: center;
    gap: 6rpx;
    height: 44rpx;
    padding: 0 16rpx;
    border-radius: $radius-pill;
    background: var(--brand-soft, #fdeee8);
    color: var(--brand-primary);
    font-size: 21rpx;
  }
}

.ph {
  color: $color-faint;
  font-size: 23rpx;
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
