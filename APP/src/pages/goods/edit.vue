<template>
  <view class="page" :style="themeVars">
    <view v-if="forcedReason" class="force">
      <lb-icon name="alert" :size="30" color="#D6453D" />
      <view class="force__body">
        <text class="force__title">平台强制下架原因</text>
        <text class="force__reason">{{ forcedReason }}</text>
        <text class="force__tip">修改并保存后，服务将重新进入审核</text>
      </view>
    </view>

    <view class="card">
      <view class="card__head">
        <text class="card__title">服务图片</text>
        <text class="card__hint">最多 6 张，第一张为封面</text>
      </view>
      <lb-image-uploader v-model="images" :max="6" add-text="添加图片" tip="建议上传真实服务场景，清晰的封面更容易被点击" />
    </view>

    <view class="card">
      <view class="card__head">
        <text class="card__title">基础信息</text>
      </view>
      <view class="field">
        <text class="field__label">服务名称</text>
        <input v-model="title" name="serviceTitle" class="field__input" placeholder="例如：成都老城烟火 · 一日陪游" placeholder-class="field__ph" maxlength="30" />
      </view>
      <view class="field">
        <text class="field__label">服务类型</text>
        <picker :range="types" :value="typeIndex" @change="onTypeChange">
          <view class="field__picker">
            <text :class="{ 'is-placeholder': !type }">{{ type || '请选择服务类型' }}</text>
            <lb-icon name="chevron-right" :size="22" color="#B7AFA4" />
          </view>
        </picker>
      </view>
      <view class="field">
        <text class="field__label">服务定价</text>
        <view class="field__price">
          <text class="field__currency">¥</text>
          <input v-model="price" name="servicePrice" class="field__input" type="digit" placeholder="0.00" placeholder-class="field__ph" />
          <text class="field__unit">{{ priceUnit }}</text>
        </view>
      </view>
      <view class="field">
        <text class="field__label">参考时长</text>
        <input v-model="duration" name="serviceDuration" class="field__input" placeholder="例如：8 小时 / 3 天 2 晚" placeholder-class="field__ph" maxlength="20" />
      </view>
    </view>

    <view class="card">
      <view class="card__head">
        <text class="card__title">服务区域</text>
        <text class="card__hint">可多选，与首页地域筛选联动</text>
      </view>
      <view class="regions">
        <view
          v-for="city in regionOptions"
          :key="city"
          class="region"
          :class="{ 'is-active': regions.includes(city) }"
          @tap="toggleRegion(city)"
        >
          {{ city }}
        </view>
      </view>
    </view>

    <view class="card">
      <view class="card__head">
        <text class="card__title">服务详情</text>
      </view>
      <textarea
        v-model="desc"
        name="serviceDesc"
        class="textarea"
        placeholder="介绍你的路线、节奏与独特体验，让游客知道为什么值得选择你"
        placeholder-class="field__ph"
        maxlength="500"
        :auto-height="true"
      />
      <text class="counter">{{ desc.length }}/500</text>

      <text class="sub-title">服务包含（每行一条）</text>
      <textarea
        v-model="includes"
        name="serviceIncludes"
        class="textarea textarea--small"
        placeholder="地陪讲解 8 小时&#10;本地早餐一份"
        placeholder-class="field__ph"
        :auto-height="true"
      />

      <text class="sub-title">服务不含（每行一条）</text>
      <textarea
        v-model="excludes"
        name="serviceExcludes"
        class="textarea textarea--small"
        placeholder="景点门票&#10;交通费用"
        placeholder-class="field__ph"
        :auto-height="true"
      />

      <text class="sub-title">注意事项</text>
      <textarea
        v-model="notice"
        name="serviceNotice"
        class="textarea textarea--small"
        placeholder="例如：行程以步行为主，请穿舒适的鞋子"
        placeholder-class="field__ph"
        :auto-height="true"
      />
    </view>

    <view class="bottom-space" />

    <view class="footer">
      <lb-button block size="lg" :loading="saving" @tap="save">保存并提交</lb-button>
    </view>
  </view>
</template>

<script setup>
import { computed, ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { themeVars } from '@/store/app'
import { findGoods, loadGoodsDetail, saveGoods } from '@/store/goods'
import { isGuide, userStore } from '@/store/user'
import { toast } from '@/utils/format'

const types = ['城市漫步', '美食探店', '周边包车', '摄影跟拍', '亲子研学']
const regionOptions = ['成都', '重庆', '杭州', '大理', '厦门', '西安', '长沙', '苏州', '三亚', '北京', '上海', '丽江']

const id = ref('')
const images = ref([])
const title = ref('')
const type = ref('')
const typeIndex = ref(0)
const price = ref('')
const duration = ref('')
const regions = ref([])
const desc = ref('')
const includes = ref('')
const excludes = ref('')
const notice = ref('')
const forcedReason = ref('')
const saving = ref(false)

const priceUnit = computed(() => (type.value === '摄影跟拍' ? '/ 组' : type.value === '周边包车' ? '/ 人' : '/ 天'))

onLoad(async (options) => {
  if (!userStore.loggedIn) {
    uni.redirectTo({ url: '/pages/login/index' })
    return
  }
  if (!isGuide.value) {
    toast('请先切换为地陪视角')
    setTimeout(() => uni.navigateBack(), 800)
    return
  }
  if (!options.id) return
  id.value = options.id
  uni.showLoading({ title: '加载中…', mask: true })
  try {
    const item = (await loadGoodsDetail(options.id)) || findGoods(options.id)
    images.value = [...(item.images || [])]
    title.value = item.title
    type.value = item.type
    typeIndex.value = Math.max(0, types.indexOf(item.type))
    price.value = String(item.price)
    duration.value = item.duration
    regions.value = [...(item.region || [])]
    desc.value = item.desc
    includes.value = (item.includes || []).join('\n')
    excludes.value = (item.excludes || []).join('\n')
    notice.value = item.notice
    forcedReason.value = item.forcedOff ? item.forceReason : ''
  } catch (err) {
    toast(err.message)
  } finally {
    uni.hideLoading()
  }
})

function onTypeChange(event) {
  typeIndex.value = Number(event.detail.value)
  type.value = types[typeIndex.value]
}

function toggleRegion(city) {
  const index = regions.value.indexOf(city)
  if (index > -1) {
    regions.value.splice(index, 1)
  } else {
    regions.value.push(city)
  }
}

function splitLines(value) {
  return value
    .split('\n')
    .map((item) => item.trim())
    .filter(Boolean)
}

async function save() {
  if (!images.value.length) {
    toast('至少上传 1 张服务图片')
    return
  }
  if (title.value.trim().length < 2) {
    toast('请填写服务名称')
    return
  }
  if (!type.value) {
    toast('请选择服务类型')
    return
  }
  if (!price.value || Number(price.value) <= 0) {
    toast('请填写正确的服务定价')
    return
  }
  if (!duration.value.trim()) {
    toast('请填写参考服务时长')
    return
  }
  if (!regions.value.length) {
    toast('请至少选择一个服务区域')
    return
  }
  if (desc.value.trim().length < 5) {
    toast('请补充服务详情')
    return
  }
  if (saving.value) return

  saving.value = true
  uni.showLoading({ title: '保存中…', mask: true })
  try {
    await saveGoods({
      id: id.value || undefined,
      title: title.value.trim(),
      type: type.value,
      price: Number(price.value),
      unit: priceUnit.value,
      duration: duration.value.trim(),
      region: [...regions.value],
      images: [...images.value],
      cover: images.value[0],
      desc: desc.value.trim(),
      includes: splitLines(includes.value),
      excludes: splitLines(excludes.value),
      notice: notice.value.trim(),
      tags: [type.value, duration.value.trim()]
    })
    uni.hideLoading()
    uni.showToast({ title: id.value ? '已保存' : '发布成功', icon: 'success' })
    setTimeout(() => uni.navigateBack(), 600)
  } catch (err) {
    uni.hideLoading()
    toast(err.message)
  } finally {
    saving.value = false
  }
}
</script>

<style lang="scss" scoped>
.page {
  padding: 24rpx 32rpx 0;
}

.force {
  display: flex;
  align-items: flex-start;
  gap: 12rpx;
  margin-bottom: 22rpx;
  padding: 22rpx;
  border-radius: $radius-lg;
  background: #fbeceb;

  &__body {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 6rpx;
  }

  &__title {
    font-size: 25rpx;
    font-weight: 700;
    color: $color-danger;
  }

  &__reason {
    font-size: 22rpx;
    line-height: 1.6;
    color: #a2504a;
  }

  &__tip {
    font-size: 19rpx;
    color: #b87a74;
  }
}

.card {
  margin-bottom: 22rpx;
  padding: 26rpx;
  border-radius: $radius-lg;
  background: $color-surface;
  box-shadow: $shadow-card;

  &__head {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    gap: 16rpx;
    margin-bottom: 18rpx;
  }

  &__title {
    font-size: 28rpx;
    font-weight: 700;
    color: $color-ink;
  }

  &__hint {
    font-size: 19rpx;
    color: $color-faint;
  }
}

.field {
  display: flex;
  align-items: center;
  gap: 18rpx;
  min-height: 88rpx;
  border-bottom: 1rpx solid $color-line;

  &:last-child {
    border-bottom: none;
  }

  &__label {
    width: 150rpx;
    font-size: 24rpx;
    color: $color-muted;
    flex-shrink: 0;
  }

  &__input {
    flex: 1;
    font-size: 26rpx;
    color: $color-ink;
  }

  &__ph {
    color: $color-faint;
    font-size: 23rpx;
  }

  &__picker {
    flex: 1;
    display: flex;
    align-items: center;
    justify-content: flex-end;
    gap: 6rpx;
    font-size: 26rpx;
    color: $color-ink;

    .is-placeholder {
      color: $color-faint;
      font-size: 23rpx;
    }
  }

  &__price {
    flex: 1;
    display: flex;
    align-items: center;
    gap: 4rpx;
  }

  &__currency {
    font-size: 26rpx;
    font-weight: 600;
    color: var(--brand-primary);
  }

  &__unit {
    font-size: 20rpx;
    color: $color-faint;
  }
}

.regions {
  display: flex;
  flex-wrap: wrap;
  gap: 12rpx;
}

.region {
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

.textarea {
  width: 100%;
  min-height: 170rpx;
  padding: 18rpx;
  border-radius: $radius-md;
  background: $color-surface-alt;
  font-size: 24rpx;
  line-height: 1.65;
  color: $color-ink;

  &--small {
    min-height: 110rpx;
    margin-top: 10rpx;
  }
}

.counter {
  display: block;
  margin-top: 8rpx;
  text-align: right;
  font-size: 19rpx;
  color: $color-faint;
}

.sub-title {
  display: block;
  margin-top: 24rpx;
  font-size: 22rpx;
  color: $color-muted;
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
