<template>
  <view class="page" :style="themeVars">
    <image class="bg" :src="bgImage" mode="aspectFill" />
    <view class="bg-mask" />

    <view class="nav">
      <view class="nav__back" @tap="back">
        <lb-icon name="chevron-left" :size="38" color="#FFFFFF" />
      </view>
      <text class="nav__brand">旅伴 · LVBAN</text>
    </view>

    <view class="hero">
      <text class="hero__eyebrow">FIND A LOCAL</text>
      <text class="hero__title">找一位<br />懂这座城的人</text>
      <text class="hero__sub">本地人带路 · 实名认证 · 平台担保</text>
    </view>

    <view class="panel">
      <view class="panel__handle" />
      <text class="panel__title">手机号登录</text>
      <text class="panel__desc">未注册的手机号将自动创建账号</text>

      <view class="field">
        <text class="field__prefix">+86</text>
        <input
          v-model="phone"
          name="phone"
          class="field__input"
          type="number"
          maxlength="11"
          placeholder="请输入手机号"
          placeholder-class="field__placeholder"
        />
        <view v-if="phone" class="field__clear" @tap="phone = ''">
          <lb-icon name="close" :size="20" color="#B7AFA4" />
        </view>
      </view>

      <view class="field">
        <input
          v-model="code"
          name="smsCode"
          class="field__input"
          type="number"
          maxlength="6"
          placeholder="6 位短信验证码"
          placeholder-class="field__placeholder"
        />
        <text
          class="field__code"
          :class="{ 'is-disabled': countdown > 0 }"
          @tap="sendCode"
        >
          {{ countdown > 0 ? `${countdown}s 后重发` : '获取验证码' }}
        </text>
      </view>
      <text class="hint">演示环境验证码：123456</text>

      <view class="agreement" @tap="agreed = !agreed">
        <view class="checkbox" :class="{ 'is-checked': agreed }">
          <lb-icon v-if="agreed" name="check" :size="20" color="#FFFFFF" />
        </view>
        <text class="agreement__text">
          我已阅读并同意
          <text class="agreement__link" @tap.stop="showDoc('用户协议')">《用户协议》</text>
          与
          <text class="agreement__link" @tap.stop="showDoc('隐私政策')">《隐私政策》</text>
        </text>
      </view>

      <lb-button block size="lg" :loading="submitting" @tap="submit">登录 / 注册</lb-button>

      <view class="skip" @tap="skip">
        <text>先随便逛逛</text>
        <lb-icon name="chevron-right" :size="20" color="#B7AFA4" />
      </view>
    </view>
  </view>
</template>

<script setup>
import { computed, onUnmounted, ref } from 'vue'
import { themeVars, syncUserData } from '@/store/app'
import { login } from '@/store/user'
import { post } from '@/utils/request'
import { toast } from '@/utils/format'

const bgImage = '/static/art/old-town-sunset.svg'

const phone = ref('')
const code = ref('')
const agreed = ref(false)
const countdown = ref(0)
const submitting = ref(false)
let timer = null

const phoneValid = computed(() => /^1[3-9]\d{9}$/.test(phone.value))

async function sendCode() {
  if (countdown.value > 0) return
  if (!phoneValid.value) {
    toast('请输入正确的手机号')
    return
  }
  try {
    await post('/api/auth/sms-code', { phone: phone.value })
  } catch (err) {
    toast(err.message)
    return
  }
  countdown.value = 60
  timer = setInterval(() => {
    countdown.value -= 1
    if (countdown.value <= 0) {
      clearInterval(timer)
      timer = null
    }
  }, 1000)
  toast('验证码已发送，演示验证码 123456')
}

async function submit() {
  if (!phoneValid.value) {
    toast('请输入正确的手机号')
    return
  }
  if (code.value.length !== 6) {
    toast('请输入 6 位短信验证码')
    return
  }
  if (code.value !== '123456') {
    toast('验证码错误，请重新输入')
    return
  }
  if (!agreed.value) {
    toast('请先阅读并同意用户协议与隐私政策')
    return
  }
  if (submitting.value) return
  submitting.value = true
  uni.showLoading({ title: '登录中…', mask: true })
  try {
    await login(phone.value, code.value)
    uni.hideLoading()
    uni.showToast({ title: '登录成功', icon: 'success' })
    syncUserData().catch(() => {})
    setTimeout(() => {
      if (getCurrentPages().length > 1) {
        uni.navigateBack()
      } else {
        uni.switchTab({ url: '/pages/index/index' })
      }
    }, 600)
  } catch (err) {
    uni.hideLoading()
    toast(err.message)
  } finally {
    submitting.value = false
  }
}

function showDoc(name) {
  uni.showModal({
    title: name,
    content: `这是${name}的演示内容。正式环境需接入完整的协议文本，并在收集手机号、身份证、位置等个人信息前取得用户授权。`,
    showCancel: false,
    confirmText: '我知道了',
    confirmColor: '#E8603C'
  })
}

function skip() {
  uni.switchTab({ url: '/pages/index/index' })
}

function back() {
  if (getCurrentPages().length > 1) {
    uni.navigateBack()
  } else {
    uni.switchTab({ url: '/pages/index/index' })
  }
}

onUnmounted(() => {
  if (timer) clearInterval(timer)
})
</script>

<style lang="scss" scoped>
.page {
  position: relative;
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  background: #17120e;
}

.bg {
  position: absolute;
  top: 0;
  right: 0;
  bottom: 0;
  left: 0;
  width: 100%;
  height: 100%;
}

.bg-mask {
  position: absolute;
  top: 0;
  right: 0;
  bottom: 0;
  left: 0;
  background: linear-gradient(180deg, rgba(18, 14, 10, 0.55) 0%, rgba(18, 14, 10, 0.1) 34%, rgba(18, 14, 10, 0.72) 68%, #17120e 100%);
}

.nav {
  position: relative;
  z-index: 2;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: calc(var(--status-bar-height) + 20rpx) 28rpx 0;

  &__back {
    width: 68rpx;
    height: 68rpx;
    border-radius: 50%;
    background: rgba(255, 255, 255, 0.16);
    backdrop-filter: blur(10rpx);
    display: flex;
    align-items: center;
    justify-content: center;
  }

  &__brand {
    font-size: 20rpx;
    letter-spacing: 3rpx;
    color: rgba(255, 255, 255, 0.7);
  }
}

.hero {
  position: relative;
  z-index: 2;
  padding: 80rpx 44rpx 0;

  &__eyebrow {
    font-size: 18rpx;
    letter-spacing: 5rpx;
    color: rgba(255, 255, 255, 0.55);
  }

  &__title {
    display: block;
    margin-top: 18rpx;
    font-size: 66rpx;
    line-height: 1.28;
    font-weight: 800;
    letter-spacing: 2rpx;
    color: #fff;
    text-shadow: 0 6rpx 30rpx rgba(0, 0, 0, 0.35);
  }

  &__sub {
    display: block;
    margin-top: 20rpx;
    font-size: 22rpx;
    letter-spacing: 1rpx;
    color: rgba(255, 255, 255, 0.72);
  }
}

.panel {
  position: relative;
  z-index: 2;
  margin-top: auto;
  padding: 20rpx 44rpx;
  border-radius: 48rpx 48rpx 0 0;
  background: #fff;
  @include safe-bottom(30rpx);

  &__handle {
    width: 68rpx;
    height: 8rpx;
    border-radius: $radius-pill;
    background: $color-line-strong;
    margin: 0 auto 26rpx;
  }

  &__title {
    display: block;
    font-size: 40rpx;
    font-weight: 800;
    color: $color-ink;
    letter-spacing: 1rpx;
  }

  &__desc {
    display: block;
    margin-top: 8rpx;
    font-size: 22rpx;
    color: $color-faint;
  }
}

.field {
  display: flex;
  align-items: center;
  gap: 14rpx;
  height: 96rpx;
  margin-top: 22rpx;
  padding: 0 24rpx;
  border-radius: $radius-md;
  background: $color-surface-alt;
  border: 1rpx solid transparent;

  &__prefix {
    font-size: 26rpx;
    font-weight: 600;
    color: $color-ink-2;
    padding-right: 16rpx;
    border-right: 1rpx solid $color-line-strong;
  }

  &__input {
    flex: 1;
    height: 100%;
    font-size: 28rpx;
    color: $color-ink;
    letter-spacing: 0.5rpx;
  }

  &__placeholder {
    color: $color-faint;
    font-size: 25rpx;
    letter-spacing: 0;
  }

  &__clear {
    padding: 6rpx;
  }

  &__code {
    font-size: 23rpx;
    font-weight: 600;
    color: var(--brand-primary);
    padding-left: 20rpx;
    border-left: 1rpx solid $color-line-strong;
    white-space: nowrap;

    &.is-disabled {
      color: $color-faint;
      font-weight: 400;
    }
  }
}

.hint {
  display: block;
  margin: 10rpx 0 0 6rpx;
  font-size: 19rpx;
  color: $color-faint;
}

.agreement {
  display: flex;
  align-items: flex-start;
  gap: 10rpx;
  margin: 26rpx 0 24rpx;
}

.checkbox {
  width: 32rpx;
  height: 32rpx;
  border-radius: 50%;
  border: 2rpx solid $color-line-strong;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  margin-top: 4rpx;

  &.is-checked {
    background: var(--brand-primary);
    border-color: var(--brand-primary);
  }
}

.agreement__text {
  flex: 1;
  font-size: 20rpx;
  line-height: 1.6;
  color: $color-muted;
}

.agreement__link {
  color: var(--brand-primary);
}

.skip {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 4rpx;
  margin-top: 26rpx;
  font-size: 22rpx;
  color: $color-faint;
}

@media (max-height: 720px) {
  .hero {
    padding-top: 36rpx;

    &__title {
      font-size: 54rpx;
    }

    &__sub {
      margin-top: 12rpx;
    }
  }

  .panel {
    padding-top: 12rpx;

    &__handle {
      margin-bottom: 16rpx;
    }
  }

  .field {
    margin-top: 16rpx;
    height: 88rpx;
  }

  .agreement {
    margin: 18rpx 0;
  }
}
</style>
