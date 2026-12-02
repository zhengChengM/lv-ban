<template>
  <view class="page" :style="themeVars">
    <view class="card">
      <textarea
        v-model="content"
        name="postContent"
        class="editor"
        placeholder="分享这一刻的旅行片段…"
        placeholder-class="editor__placeholder"
        maxlength="500"
        :auto-height="true"
        :show-confirm-bar="false"
        :cursor-spacing="140"
      />
      <view class="editor__counter">{{ content.length }}/500</view>

      <lb-image-uploader v-model="images" :max="9" add-text="添加照片" tip="最多 9 张，支持相册或相机，发布前可预览" />

      <view class="location-row">
        <view class="location-row__left">
          <lb-icon name="location" :size="30" color="var(--brand-primary)" />
          <view class="location-row__text">
            <text class="location-row__title">添加位置</text>
            <text class="location-row__desc">{{ withLocation ? `${city} · 当前位置` : '让同城的人更容易看到' }}</text>
          </view>
        </view>
        <view class="switch" :class="{ 'is-on': withLocation }" @tap="withLocation = !withLocation">
          <view class="switch__knob" />
        </view>
      </view>

      <view v-if="isGuide" class="location-row" @tap="openGoodsSheet">
        <view class="location-row__left">
          <lb-icon name="bag" :size="30" color="var(--brand-primary)" />
          <view class="location-row__text">
            <text class="location-row__title">挂载服务</text>
            <text class="location-row__desc">{{ selectedGoods ? selectedGoods.title : '选择 1 条自己的服务商品' }}</text>
          </view>
        </view>
        <view v-if="selectedGoods" class="location-row__clear" @tap.stop="selectedGoods = null">
          <lb-icon name="close" :size="22" color="#8C847A" />
        </view>
        <lb-icon v-else name="chevron-right" :size="24" color="#B7AFA4" />
      </view>
    </view>

    <view v-if="isGuide" class="verify">
      <view class="verify__icon">
        <lb-icon name="shield" :size="34" color="var(--brand-primary)" />
      </view>
      <view class="verify__body">
        <text class="verify__title">发布前需要人脸活体核验</text>
        <text class="verify__desc">为保障社区内容真实可信，地陪每次发布动态前都需完成核验</text>
      </view>
      <view class="verify__status">
        <lb-icon name="check-circle" :size="22" color="#2F9E6B" />
        <text>发布时核验</text>
      </view>
    </view>

    <view class="rules">
      <text class="rules__title">发布须知</text>
      <text class="rules__item">· 内容会经过合规校验，请勿发布违规信息</text>
      <text class="rules__item">· 地陪可挂载 1 条自己的服务商品，游客无挂载权限</text>
      <text class="rules__item">· 图片最多 9 张，建议上传真实旅行照片</text>
    </view>

    <view class="bottom-space" />

    <view class="footer">
      <view class="footer__hint">发布即表示同意《社区内容规范》</view>
      <lb-button block size="lg" :loading="submitting" :disabled="!canSubmit" @tap="submit">
        发布动态
      </lb-button>
    </view>

    <lb-sheet v-model:visible="goodsSheet" title="选择挂载服务">
      <view class="sheet-list">
        <view
          v-for="item in myOnlineGoods"
          :key="item.id"
          class="sheet-item"
          :class="{ 'is-active': selectedGoods && selectedGoods.id === item.id }"
          @tap="pickGoods(item)"
        >
          <image class="sheet-item__cover" :src="item.cover" mode="aspectFill" />
          <view class="sheet-item__body">
            <text class="sheet-item__title">{{ item.title }}</text>
            <text class="sheet-item__meta">{{ item.duration }} · 已售 {{ item.sold }}</text>
          </view>
          <text class="sheet-item__price">¥{{ item.price }}</text>
        </view>
        <lb-empty v-if="!myOnlineGoods.length" icon="bag" title="暂无上架中的服务" desc="先发布一条服务商品再来挂载" />
      </view>
    </lb-sheet>
  </view>
</template>

<script setup>
import { computed, ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { appStore, themeVars } from '@/store/app'
import { myGoods } from '@/store/goods'
import { addPost } from '@/store/community'
import { isGuide, userStore } from '@/store/user'
import { toast } from '@/utils/format'

const content = ref('')
const images = ref([])
const withLocation = ref(true)
const selectedGoods = ref(null)
const goodsSheet = ref(false)
const submitting = ref(false)

const city = computed(() => appStore.city)
const myOnlineGoods = computed(() => myGoods.value.filter((item) => item.online))
const canSubmit = computed(() => content.value.trim().length > 0 && images.value.length > 0)

onLoad(() => {
  if (!userStore.loggedIn) {
    uni.redirectTo({ url: '/pages/login/index' })
  }
})

function openGoodsSheet() {
  if (!isGuide.value) {
    toast('游客暂不支持挂载服务')
    return
  }
  goodsSheet.value = true
}

function pickGoods(item) {
  selectedGoods.value = item
  goodsSheet.value = false
}

function verifyFace() {
  return new Promise((resolve) => {
    uni.showLoading({ title: '活体核验中…', mask: true })
    setTimeout(() => {
      uni.hideLoading()
      userStore.faceVerified = true
      resolve(true)
    }, 1200)
  })
}

async function submit() {
  if (!content.value.trim()) {
    toast('写点内容再发布吧')
    return
  }
  if (!images.value.length) {
    toast('至少上传 1 张图片')
    return
  }
  if (submitting.value) return
  submitting.value = true
  if (isGuide.value) {
    await verifyFace()
  }
  uni.showLoading({ title: '内容合规校验…', mask: true })
  try {
    await addPost({
      content: content.value.trim(),
      images: [...images.value],
      location: withLocation.value ? `${city.value} · 当前位置` : '',
      goodsId: selectedGoods.value ? selectedGoods.value.id : '',
      city: city.value
    })
    uni.hideLoading()
    uni.showToast({ title: '发布成功', icon: 'success' })
    setTimeout(() => {
      uni.navigateBack()
    }, 600)
  } catch (err) {
    uni.hideLoading()
    toast(err.message)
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
}

.editor {
  width: 100%;
  min-height: 220rpx;
  font-size: 30rpx;
  line-height: 1.7;
  color: $color-ink;

  &__placeholder {
    color: $color-faint;
    font-size: 29rpx;
  }

  &__counter {
    text-align: right;
    font-size: 21rpx;
    color: $color-faint;
    margin: 6rpx 0 22rpx;
  }
}

.location-row {
  display: flex;
  align-items: center;
  gap: 16rpx;
  padding: 22rpx 0;
  border-top: 1rpx solid $color-line;

  &__left {
    flex: 1;
    display: flex;
    align-items: center;
    gap: 14rpx;
    min-width: 0;
  }

  &__text {
    display: flex;
    flex-direction: column;
    gap: 4rpx;
    min-width: 0;
  }

  &__title {
    font-size: 27rpx;
    color: $color-ink;
    font-weight: 500;
  }

  &__desc {
    font-size: 21rpx;
    color: $color-faint;
    overflow: hidden;
    white-space: nowrap;
    text-overflow: ellipsis;
    max-width: 440rpx;
  }

  &__clear {
    width: 44rpx;
    height: 44rpx;
    border-radius: 50%;
    background: $color-surface-alt;
    display: flex;
    align-items: center;
    justify-content: center;
  }
}

.switch {
  width: 82rpx;
  height: 46rpx;
  border-radius: $radius-pill;
  background: $color-line-strong;
  padding: 4rpx;
  transition: background 0.2s ease;

  &__knob {
    width: 38rpx;
    height: 38rpx;
    border-radius: 50%;
    background: #fff;
    box-shadow: 0 2rpx 8rpx rgba(0, 0, 0, 0.16);
    transition: transform 0.2s ease;
  }

  &.is-on {
    background: var(--brand-primary);

    .switch__knob {
      transform: translateX(36rpx);
    }
  }
}

.verify {
  display: flex;
  align-items: center;
  gap: 16rpx;
  margin-top: 22rpx;
  padding: 22rpx;
  border-radius: $radius-lg;
  background: var(--brand-soft, #fdeee8);

  &__icon {
    width: 64rpx;
    height: 64rpx;
    border-radius: 50%;
    background: rgba(255, 255, 255, 0.7);
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }

  &__body {
    flex: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 4rpx;
  }

  &__title {
    font-size: 25rpx;
    font-weight: 600;
    color: $color-ink;
  }

  &__desc {
    font-size: 20rpx;
    line-height: 1.5;
    color: $color-muted;
  }

  &__status {
    display: flex;
    align-items: center;
    gap: 4rpx;
    font-size: 20rpx;
    color: $color-success;
    flex-shrink: 0;
  }
}

.rules {
  margin-top: 26rpx;
  padding: 0 8rpx;
  display: flex;
  flex-direction: column;
  gap: 10rpx;

  &__title {
    font-size: 23rpx;
    font-weight: 600;
    color: $color-muted;
  }

  &__item {
    font-size: 21rpx;
    line-height: 1.6;
    color: $color-faint;
  }
}

.bottom-space {
  height: 220rpx;
}

.footer {
  position: fixed;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 60;
  padding: 18rpx 32rpx;
  background: rgba(255, 255, 255, 0.97);
  backdrop-filter: blur(18rpx);
  box-shadow: 0 -8rpx 30rpx rgba(72, 52, 34, 0.06);
  @include safe-bottom(18rpx);

  &__hint {
    text-align: center;
    font-size: 20rpx;
    color: $color-faint;
    margin-bottom: 12rpx;
  }
}

.sheet-list {
  display: flex;
  flex-direction: column;
  gap: 14rpx;
  padding-bottom: 20rpx;
}

.sheet-item {
  display: flex;
  align-items: center;
  gap: 16rpx;
  padding: 16rpx;
  border-radius: $radius-md;
  background: $color-surface-alt;
  border: 2rpx solid transparent;

  &.is-active {
    border-color: var(--brand-primary);
    background: var(--brand-soft, #fdeee8);
  }

  &__cover {
    width: 104rpx;
    height: 104rpx;
    border-radius: 14rpx;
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
    font-size: 26rpx;
    font-weight: 500;
    color: $color-ink;
    overflow: hidden;
    white-space: nowrap;
    text-overflow: ellipsis;
  }

  &__meta {
    font-size: 21rpx;
    color: $color-faint;
  }

  &__price {
    font-size: 26rpx;
    font-weight: 700;
    color: var(--brand-primary);
  }
}
</style>
