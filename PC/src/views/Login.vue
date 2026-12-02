<template>
  <div class="login">
    <section class="login__visual">
      <div class="visual__art" :style="{ backgroundImage: `url(${hero})` }" />
      <div class="visual__veil" />

      <div class="visual__brand">
        <div class="brand-mark"><UiIcon name="compass" :size="22" color="#fff" :stroke-width="1.8" /></div>
        <div>
          <p class="brand-name">旅伴</p>
          <p class="brand-en">LVBAN · OPERATION</p>
        </div>
      </div>

      <div class="visual__content">
        <p class="visual__eyebrow">Local guides, real journeys</p>
        <h1 class="visual__title">和懂城的人<br />一起走进巷子深处</h1>
        <p class="visual__desc">旅伴运营中台，统一管理地陪、服务商品、订单与社区内容，让每一次在地相遇都值得被记录。</p>

        <div class="visual__stats">
          <div>
            <p class="num">36</p>
            <span>开通城市</span>
          </div>
          <div class="visual__divider" />
          <div>
            <p class="num">1,200+</p>
            <span>认证地陪</span>
          </div>
          <div class="visual__divider" />
          <div>
            <p class="num">98.6%</p>
            <span>服务好评率</span>
          </div>
        </div>

        <div class="visual__card">
          <div class="visual__card-top">
            <span class="visual__card-dot" />
            <span>今日实时</span>
          </div>
          <div class="visual__card-row">
            <span>新增订单</span>
            <b class="num">28</b>
          </div>
          <div class="visual__card-row">
            <span>成交金额</span>
            <b class="num">¥12,860</b>
          </div>
          <div class="visual__bars">
            <span v-for="(height, index) in bars" :key="index" :style="{ height: `${height}%` }" />
          </div>
        </div>
      </div>

      <p class="visual__foot">旅伴 · 和本地人一起旅行</p>
    </section>

    <section class="login__panel">
      <div class="panel__inner">
        <p class="eyebrow">Welcome back</p>
        <h2 class="panel__title">登录运营中台</h2>
        <p class="panel__desc">使用平台管理员手机号登录，管理旅伴的每一次相遇</p>

        <form class="form" @submit.prevent="submit">
          <label class="field">
            <span class="label">手机号</span>
            <div class="phone-input">
              <span class="phone-input__prefix">+86</span>
              <input
                v-model="phone"
                class="input"
                type="tel"
                maxlength="11"
                placeholder="请输入管理员手机号"
                autocomplete="username"
              />
            </div>
          </label>

          <label class="field">
            <span class="label">验证码</span>
            <div class="code-input">
              <input v-model="code" class="input" maxlength="6" placeholder="请输入 6 位验证码" />
              <button type="button" class="code-btn" :disabled="countdown > 0" @click="sendCode">
                {{ countdown > 0 ? `${countdown}s 后重发` : '获取验证码' }}
              </button>
            </div>
          </label>

          <p v-if="error" class="form__error">{{ error }}</p>

          <UiButton variant="primary" size="lg" block :loading="loading" @click="submit">进入运营中台</UiButton>
        </form>

        <div class="demo">
          <div class="demo__head">
            <UiIcon name="sparkle" :size="14" color="#c64a2a" />
            <span>演示环境</span>
          </div>
          <p class="demo__text">账号已预填，演示验证码为 123456，或直接使用演示账号登录。</p>
          <button class="demo__btn" type="button" @click="demoLogin">使用演示账号快速进入</button>
        </div>

        <p class="panel__agreement">登录即代表同意《平台服务协议》与《隐私政策》</p>
      </div>

      <p class="panel__version">旅伴运营中台 v1.0.0 · © 2026 LVBAN</p>
    </section>
  </div>
</template>

<script setup>
import { onBeforeUnmount, ref } from 'vue'
import { useRouter } from 'vue-router'
import UiIcon from '@/components/ui/UiIcon.vue'
import UiButton from '@/components/ui/UiButton.vue'
import { login } from '@/store/session'
import { toast } from '@/store/ui'

const router = useRouter()

const hero = '/art/west-lake.svg'
const phone = ref('18600186000')
const code = ref('')
const error = ref('')
const loading = ref(false)
const countdown = ref(0)
let timer = null

const bars = [34, 52, 44, 68, 58, 82, 73, 92, 78, 96, 88, 100]

function sendCode() {
  if (!/^1\d{10}$/.test(phone.value)) {
    error.value = '请输入正确的手机号'
    return
  }
  error.value = ''
  countdown.value = 60
  toast('验证码已发送（演示）', 'info')
  clearInterval(timer)
  timer = setInterval(() => {
    countdown.value -= 1
    if (countdown.value <= 0) clearInterval(timer)
  }, 1000)
}

async function submit() {
  if (!/^1\d{10}$/.test(phone.value)) {
    error.value = '请输入正确的手机号'
    return
  }
  if (code.value.length < 6) {
    error.value = '请输入 6 位验证码'
    return
  }
  await signIn(phone.value, code.value)
}

async function demoLogin() {
  phone.value = '18600186000'
  code.value = '123456'
  await signIn(phone.value, code.value)
}

async function signIn(phoneText, codeText) {
  error.value = ''
  loading.value = true
  try {
    const admin = await login(phoneText, codeText)
    toast(`欢迎回来，${admin.name}`)
    router.push('/dashboard')
  } catch (err) {
    error.value = err.message || '登录失败，请稍后重试'
  } finally {
    loading.value = false
  }
}

onBeforeUnmount(() => clearInterval(timer))
</script>

<style scoped>
.login {
  display: grid;
  grid-template-columns: minmax(0, 1.08fr) minmax(0, 1fr);
  min-height: 100vh;
  background: var(--bg);
}

/* 左侧视觉 */
.login__visual {
  position: relative;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  padding: 34px 46px 28px;
  color: #fff;
  background: linear-gradient(150deg, #3d2a22 0%, #6b3b2a 46%, #b4502f 100%);
}

.visual__art {
  position: absolute;
  inset: 0;
  background-size: cover;
  background-position: center;
  opacity: 0.5;
  transform: scale(1.04);
}

.visual__veil {
  position: absolute;
  inset: 0;
  background: linear-gradient(160deg, rgba(32, 22, 16, 0.72) 0%, rgba(58, 30, 20, 0.5) 45%, rgba(150, 58, 33, 0.62) 100%);
}

.visual__brand {
  position: relative;
  display: flex;
  align-items: center;
  gap: 11px;
}

.brand-mark {
  width: 38px;
  height: 38px;
  border-radius: 12px;
  background: rgba(255, 255, 255, 0.14);
  border: 1px solid rgba(255, 255, 255, 0.26);
  backdrop-filter: blur(6px);
  display: flex;
  align-items: center;
  justify-content: center;
}

.brand-name {
  font-size: 16px;
  font-weight: 600;
  letter-spacing: 0.14em;
  line-height: 1.2;
}

.brand-en {
  font-size: 8.5px;
  letter-spacing: 0.22em;
  opacity: 0.6;
}

.visual__content {
  position: relative;
  margin-top: auto;
  max-width: 520px;
  padding-bottom: 20px;
}

.visual__eyebrow {
  font-size: 10px;
  letter-spacing: 0.26em;
  text-transform: uppercase;
  opacity: 0.62;
}

.visual__title {
  margin-top: 14px;
  font-size: 41px;
  line-height: 1.28;
  font-weight: 600;
  letter-spacing: 0.01em;
}

.visual__desc {
  margin-top: 14px;
  font-size: 12.5px;
  line-height: 1.9;
  opacity: 0.72;
  max-width: 420px;
}

.visual__stats {
  display: flex;
  align-items: center;
  gap: 26px;
  margin-top: 30px;
}

.visual__stats p {
  font-size: 25px;
  font-weight: 600;
  line-height: 1.2;
}

.visual__stats span {
  font-size: 10px;
  opacity: 0.6;
  letter-spacing: 0.06em;
}

.visual__divider {
  width: 1px;
  height: 28px;
  background: rgba(255, 255, 255, 0.18);
}

.visual__card {
  position: absolute;
  right: -190px;
  bottom: 42px;
  width: 214px;
  padding: 15px 16px;
  border-radius: 16px;
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.18);
  backdrop-filter: blur(14px);
  box-shadow: 0 24px 50px -30px rgba(0, 0, 0, 0.6);
}

.visual__card-top {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 9.5px;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  opacity: 0.66;
}

.visual__card-dot {
  width: 5px;
  height: 5px;
  border-radius: 50%;
  background: #ffb18f;
  box-shadow: 0 0 0 3px rgba(255, 177, 143, 0.22);
}

.visual__card-row {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  margin-top: 9px;
  font-size: 11px;
  opacity: 0.75;
}

.visual__card-row b {
  font-size: 14px;
  font-weight: 600;
  opacity: 1;
}

.visual__bars {
  display: flex;
  align-items: flex-end;
  gap: 4px;
  height: 36px;
  margin-top: 12px;
}

.visual__bars span {
  flex: 1;
  border-radius: 2px 2px 0 0;
  background: linear-gradient(180deg, rgba(255, 197, 168, 0.9), rgba(255, 255, 255, 0.14));
}

.visual__foot {
  position: relative;
  margin-top: auto;
  font-size: 10px;
  letter-spacing: 0.18em;
  opacity: 0.4;
}

/* 右侧表单 */
.login__panel {
  position: relative;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  padding: 40px 40px 30px;
  background: var(--sidebar);
}

.panel__inner {
  width: 100%;
  max-width: 352px;
}

.panel__title {
  margin-top: 6px;
  font-size: 27px;
  font-weight: 600;
  letter-spacing: -0.01em;
}

.panel__desc {
  margin-top: 7px;
  font-size: 12px;
  color: var(--muted);
}

.form {
  display: flex;
  flex-direction: column;
  gap: 15px;
  margin-top: 28px;
}

.field {
  gap: 7px;
}

.phone-input,
.code-input {
  position: relative;
  display: flex;
  align-items: center;
}

.phone-input__prefix {
  position: absolute;
  left: 12px;
  font-size: 12px;
  color: var(--muted);
  padding-right: 9px;
  border-right: 1px solid var(--line);
  line-height: 1;
}

.phone-input .input {
  padding-left: 52px;
}

.code-input .input {
  padding-right: 104px;
}

.code-btn {
  position: absolute;
  right: 7px;
  height: 27px;
  padding: 0 9px;
  border-radius: 7px;
  font-size: 11px;
  color: var(--brand-deep);
  background: var(--brand-soft);
  transition: opacity 0.16s ease;
}

.code-btn:hover:not(:disabled) {
  background: var(--brand-tint);
}

.code-btn:disabled {
  color: var(--faint);
  background: var(--surface-alt);
  cursor: default;
}

.form__error {
  font-size: 11.5px;
  color: var(--danger);
  margin-top: -4px;
}

.demo {
  margin-top: 22px;
  padding: 13px 14px;
  border-radius: 12px;
  background: #fdf7f1;
  border: 1px dashed #eedccb;
}

.demo__head {
  display: flex;
  align-items: center;
  gap: 5px;
  font-size: 11px;
  font-weight: 600;
  color: #a34e2f;
}

.demo__text {
  margin-top: 4px;
  font-size: 10.5px;
  color: #a9856f;
  line-height: 1.65;
}

.demo__btn {
  margin-top: 7px;
  font-size: 11px;
  color: var(--brand-deep);
  font-weight: 500;
}

.demo__btn:hover {
  text-decoration: underline;
}

.panel__agreement {
  margin-top: 20px;
  font-size: 10px;
  color: var(--faint);
  text-align: center;
}

.panel__version {
  position: absolute;
  bottom: 22px;
  font-size: 9.5px;
  letter-spacing: 0.08em;
  color: var(--faint);
}

@media (max-width: 980px) {
  .login {
    grid-template-columns: minmax(0, 1fr);
  }

  .login__visual {
    display: none;
  }

  .login__panel {
    min-height: 100vh;
  }
}

@media (max-width: 480px) {
  .login__panel {
    padding: 26px 20px;
  }
}
</style>
