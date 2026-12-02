<template>
  <view class="page" :style="themeVars">
    <view class="status" :style="{ background: statusMeta.bg }">
      <view class="status__top">
        <view class="status__badge" :style="{ color: statusMeta.color }">
          <lb-icon :name="statusIcon" :size="26" :color="statusMeta.color" />
          <text>{{ statusMeta.label }}</text>
        </view>
        <text v-if="userStore.applyTime" class="status__time">{{ userStore.applyTime }}</text>
      </view>
      <text class="status__desc">{{ statusMeta.desc }}</text>

      <view class="steps">
        <view v-for="(step, index) in steps" :key="step" class="step" :class="{ 'is-active': index <= stepIndex }">
          <view class="step__dot">
            <lb-icon v-if="index < stepIndex" name="check" :size="18" color="#FFFFFF" />
          </view>
          <text class="step__label">{{ step }}</text>
          <view v-if="index < steps.length - 1" class="step__line" />
        </view>
      </view>

      <view v-if="effectiveStatus === 'rejected'" class="reject">
        <lb-icon name="alert" :size="26" color="#D6453D" />
        <view class="reject__body">
          <text class="reject__title">驳回原因</text>
          <text class="reject__reason">{{ userStore.applyReason }}</text>
        </view>
      </view>
    </view>

    <block v-if="canEdit">
      <view class="card">
        <view class="card__head">
          <text class="card__title">基础资料</text>
          <text class="card__hint">用于匹配同城游客</text>
        </view>

        <text class="label">可服务时段（可多选）</text>
        <view class="chips">
          <view
            v-for="item in serviceTimes"
            :key="item"
            class="chip"
            :class="{ 'is-active': times.includes(item) }"
            @tap="toggleItem(times, item)"
          >
            {{ item }}
          </view>
        </view>

        <text class="label">可服务区域（可多选）</text>
        <view class="chips">
          <view
            v-for="city in regionOptions"
            :key="city"
            class="chip"
            :class="{ 'is-active': regions.includes(city) }"
            @tap="toggleItem(regions, city)"
          >
            {{ city }}
          </view>
        </view>

        <text class="label">邀请码（选填）</text>
        <view class="invite">
          <input v-model="inviteCode" name="inviteCode" class="invite__input" placeholder="有邀请码可填写，仅用于渠道统计" placeholder-class="ph" maxlength="12" />
        </view>
      </view>

      <view class="card">
        <view class="card__head">
          <text class="card__title">实名认证</text>
          <text class="card__hint">仅用于资质审核</text>
        </view>
        <view class="ids">
          <view class="id-block">
            <text class="id-block__label">身份证人像面</text>
            <lb-image-uploader v-model="idFront" :max="1" add-text="上传人像面" />
          </view>
          <view class="id-block">
            <text class="id-block__label">身份证国徽面</text>
            <lb-image-uploader v-model="idBack" :max="1" add-text="上传国徽面" />
          </view>
        </view>
        <text class="tip">请确保照片清晰、四角完整、无反光；支持 jpg / png，单张不超过 5MB。</text>
      </view>

      <view class="card">
        <view class="card__head">
          <text class="card__title">人脸活体核验</text>
          <text class="card__hint">首次入驻必填</text>
        </view>
        <view class="face">
          <view class="face__icon" :class="{ 'is-done': userStore.faceVerified }">
            <lb-icon :name="userStore.faceVerified ? 'check-circle' : 'user'" :size="38" :color="userStore.faceVerified ? '#2F9E6B' : 'var(--brand-primary)'" />
          </view>
          <view class="face__body">
            <text class="face__title">{{ userStore.faceVerified ? '已完成人脸核验' : '尚未完成人脸核验' }}</text>
            <text class="face__desc">核验结果仅用于身份真实性校验，平台加密存储</text>
          </view>
          <lb-button :variant="userStore.faceVerified ? 'soft' : 'primary'" size="sm" @tap="verifyFace">
            {{ userStore.faceVerified ? '重新核验' : '开始核验' }}
          </lb-button>
        </view>
      </view>

      <view class="agreement" @tap="agreed = !agreed">
        <view class="checkbox" :class="{ 'is-checked': agreed }">
          <lb-icon v-if="agreed" name="check" :size="20" color="#FFFFFF" />
        </view>
        <text class="agreement__text">
          我承诺所提交的资料真实有效，并已阅读
          <text class="agreement__link" @tap.stop="showDoc">《地陪入驻协议》</text>
        </text>
      </view>

      <view class="bottom-space" />
      <view class="footer">
        <lb-button block size="lg" :loading="submitting" @tap="submit">
          {{ effectiveStatus === 'rejected' ? '修改并重新提交' : '提交入驻申请' }}
        </lb-button>
      </view>
    </block>

    <view v-else-if="effectiveStatus === 'pending'" class="pending">
      <lb-icon name="clock" :size="48" color="#D99A2B" />
      <text class="pending__title">资料已提交，正在审核</text>
      <text class="pending__desc">预计 1-2 个工作日内完成审核，结果将通过站内消息通知你。</text>
      <lb-button variant="soft" size="md" custom-style="margin-top: 28rpx" @tap="back">返回个人中心</lb-button>
    </view>

    <view v-else class="pending">
      <lb-icon name="shield" :size="48" color="#2F9E6B" />
      <text class="pending__title">你已是认证地陪</text>
      <text class="pending__desc">可以发布服务商品、接单并提现，把熟悉的城市讲给更多人听。</text>
      <lb-button size="md" custom-style="margin-top: 28rpx" @tap="goGoodsEdit">去发布服务</lb-button>
    </view>
  </view>
</template>

<script setup>
import { computed, ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { themeVars } from '@/store/app'
import { userStore, submitApply, APPLY_STATUS, isGuide } from '@/store/user'
import { applyServiceTimes } from '@/constants/options'
import { toast } from '@/utils/format'

const serviceTimes = applyServiceTimes
const regionOptions = ['成都', '重庆', '杭州', '大理', '厦门', '西安', '长沙', '苏州', '三亚', '北京', '上海', '丽江']

const times = ref([])
const regions = ref([])
const inviteCode = ref('')
const idFront = ref([])
const idBack = ref([])
const agreed = ref(false)
const submitting = ref(false)

const effectiveStatus = computed(() => (isGuide.value ? 'approved' : userStore.applyStatus))

const statusMeta = computed(() => {
  const map = {
    none: { label: '未申请', desc: '提交资料并通过审核后，即可成为旅伴认证地陪', color: '#8C847A', bg: '#FBF7F1' },
    pending: { label: '审核中', desc: '资料已提交，预计 1-2 个工作日内完成审核', color: '#D99A2B', bg: '#FCF2DF' },
    approved: { label: '已通过', desc: '你已成为认证地陪，可以发布服务、接单与提现', color: '#2F9E6B', bg: '#EAF6F0' },
    rejected: { label: '已驳回', desc: '资料需要修改，请查看原因后重新提交', color: '#D6453D', bg: '#FBECEB' }
  }
  return map[effectiveStatus.value] || map.none
})

const statusIcon = computed(() => {
  const map = { none: 'shield', pending: 'clock', approved: 'check-circle', rejected: 'alert' }
  return map[effectiveStatus.value] || 'shield'
})

const canEdit = computed(() => ['none', 'rejected'].includes(effectiveStatus.value))

const steps = ['提交资料', '平台审核', '成为地陪']
const stepIndex = computed(() => {
  if (effectiveStatus.value === 'approved') return 2
  if (effectiveStatus.value === 'pending') return 1
  return 0
})

onLoad(() => {
  if (!userStore.loggedIn) {
    uni.redirectTo({ url: '/pages/login/index' })
    return
  }
  if (userStore.applyForm) {
    times.value = [...(userStore.applyForm.times || [])]
    regions.value = [...(userStore.applyForm.regions || [])]
    inviteCode.value = userStore.applyForm.inviteCode || ''
    idFront.value = [...(userStore.applyForm.idFront || [])]
    idBack.value = [...(userStore.applyForm.idBack || [])]
  } else if (isGuide.value) {
    times.value = ['工作日白天', '周末全天']
    regions.value = ['成都']
  }
})

function toggleItem(list, item) {
  const index = list.indexOf(item)
  if (index > -1) {
    list.splice(index, 1)
  } else {
    list.push(item)
  }
}

function verifyFace() {
  uni.showLoading({ title: '请正对屏幕…', mask: true })
  setTimeout(() => {
    uni.hideLoading()
    userStore.faceVerified = true
    toast('人脸核验通过')
  }, 1600)
}

function showDoc() {
  uni.showModal({
    title: '地陪入驻协议',
    content: '演示环境：正式上线前需接入完整协议文本，明确服务标准、分佣规则、违规处理与隐私保护条款。',
    showCancel: false,
    confirmText: '我知道了',
    confirmColor: '#E8603C'
  })
}

async function submit() {
  if (!times.value.length) {
    toast('请选择可服务时段')
    return
  }
  if (!regions.value.length) {
    toast('请选择可服务区域')
    return
  }
  if (!idFront.value.length || !idBack.value.length) {
    toast('请上传身份证正反面')
    return
  }
  if (!userStore.faceVerified) {
    toast('请先完成人脸活体核验')
    return
  }
  if (!agreed.value) {
    toast('请阅读并同意地陪入驻协议')
    return
  }
  if (submitting.value) return
  submitting.value = true
  uni.showLoading({ title: '正在提交…', mask: true })
  try {
    await submitApply({
      times: [...times.value],
      regions: [...regions.value],
      inviteCode: inviteCode.value,
      idFront: [...idFront.value],
      idBack: [...idBack.value]
    })
    uni.hideLoading()
    uni.showToast({ title: '已提交，等待审核', icon: 'success' })
    uni.pageScrollTo({ scrollTop: 0, duration: 260 })
  } catch (err) {
    uni.hideLoading()
    toast(err.message)
  } finally {
    submitting.value = false
  }
}

function back() {
  uni.navigateBack()
}

function goGoodsEdit() {
  uni.navigateTo({ url: '/pages/goods/edit' })
}
</script>

<style lang="scss" scoped>
.page {
  padding: 24rpx 32rpx 0;
}

.status {
  padding: 28rpx;
  border-radius: $radius-lg;

  &__top {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  &__badge {
    display: flex;
    align-items: center;
    gap: 6rpx;
    height: 46rpx;
    padding: 0 16rpx;
    border-radius: $radius-pill;
    background: rgba(255, 255, 255, 0.7);
    font-size: 22rpx;
    font-weight: 700;
  }

  &__time {
    font-size: 19rpx;
    color: $color-muted;
  }

  &__desc {
    display: block;
    margin-top: 14rpx;
    font-size: 23rpx;
    line-height: 1.6;
    color: $color-ink-2;
  }
}

.steps {
  display: flex;
  align-items: flex-start;
  margin-top: 26rpx;
}

.step {
  flex: 1;
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8rpx;

  &__dot {
    width: 32rpx;
    height: 32rpx;
    border-radius: 50%;
    background: rgba(255, 255, 255, 0.9);
    border: 2rpx solid #ded7ce;
    display: flex;
    align-items: center;
    justify-content: center;
    position: relative;
    z-index: 1;
  }

  &__label {
    font-size: 19rpx;
    color: $color-muted;
  }

  &__line {
    position: absolute;
    left: 50%;
    top: 15rpx;
    width: 100%;
    height: 2rpx;
    background: rgba(140, 132, 122, 0.2);
  }

  &.is-active {
    .step__dot {
      background: var(--brand-primary);
      border-color: var(--brand-primary);
    }

    .step__label {
      color: var(--brand-primary);
      font-weight: 600;
    }
  }
}

.reject {
  display: flex;
  align-items: flex-start;
  gap: 10rpx;
  margin-top: 22rpx;
  padding: 18rpx;
  border-radius: $radius-md;
  background: rgba(255, 255, 255, 0.72);

  &__body {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 4rpx;
  }

  &__title {
    font-size: 21rpx;
    font-weight: 600;
    color: $color-danger;
  }

  &__reason {
    font-size: 21rpx;
    line-height: 1.6;
    color: #a2504a;
  }
}

.card {
  margin-top: 22rpx;
  padding: 26rpx;
  border-radius: $radius-lg;
  background: $color-surface;
  box-shadow: $shadow-card;

  &__head {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    gap: 16rpx;
  }

  &__title {
    font-size: 29rpx;
    font-weight: 700;
    color: $color-ink;
  }

  &__hint {
    font-size: 19rpx;
    color: $color-faint;
  }
}

.label {
  display: block;
  margin-top: 24rpx;
  font-size: 22rpx;
  color: $color-muted;
}

.chips {
  display: flex;
  flex-wrap: wrap;
  gap: 12rpx;
  margin-top: 14rpx;
}

.chip {
  height: 56rpx;
  padding: 0 22rpx;
  border-radius: $radius-pill;
  background: $color-surface-alt;
  border: 1rpx solid $color-line;
  font-size: 22rpx;
  line-height: 54rpx;
  color: $color-ink-2;

  &.is-active {
    background: var(--brand-soft, #fdeee8);
    border-color: var(--brand-tint, #f8d5c7);
    color: var(--brand-primary);
    font-weight: 500;
  }
}

.invite {
  margin-top: 14rpx;
  height: 84rpx;
  padding: 0 22rpx;
  border-radius: $radius-md;
  background: $color-surface-alt;
  display: flex;
  align-items: center;

  &__input {
    flex: 1;
    font-size: 24rpx;
    color: $color-ink;
  }
}

.ph {
  color: $color-faint;
  font-size: 22rpx;
}

.ids {
  display: flex;
  gap: 28rpx;
  margin-top: 20rpx;
}

.id-block {
  display: flex;
  flex-direction: column;
  gap: 10rpx;

  &__label {
    font-size: 21rpx;
    color: $color-muted;
  }
}

.tip {
  display: block;
  margin-top: 16rpx;
  font-size: 20rpx;
  line-height: 1.6;
  color: $color-faint;
}

.face {
  display: flex;
  align-items: center;
  gap: 16rpx;
  margin-top: 20rpx;
  padding: 20rpx;
  border-radius: $radius-md;
  background: $color-surface-alt;

  &__icon {
    width: 72rpx;
    height: 72rpx;
    border-radius: 50%;
    background: #fff;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }

  &__body {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 4rpx;
  }

  &__title {
    font-size: 24rpx;
    font-weight: 600;
    color: $color-ink;
  }

  &__desc {
    font-size: 19rpx;
    line-height: 1.5;
    color: $color-faint;
  }
}

.agreement {
  display: flex;
  align-items: flex-start;
  gap: 10rpx;
  margin: 26rpx 6rpx 0;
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
  font-size: 21rpx;
  line-height: 1.6;
  color: $color-muted;
}

.agreement__link {
  color: var(--brand-primary);
}

.pending {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  margin-top: 22rpx;
  padding: 60rpx 36rpx;
  border-radius: $radius-lg;
  background: $color-surface;
  box-shadow: $shadow-card;

  &__title {
    margin-top: 18rpx;
    font-size: 30rpx;
    font-weight: 700;
    color: $color-ink;
  }

  &__desc {
    margin-top: 10rpx;
    font-size: 23rpx;
    line-height: 1.7;
    color: $color-muted;
  }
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
