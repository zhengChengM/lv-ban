<template>
  <view class="lb-uploader">
    <view class="lb-uploader__grid">
      <view v-for="(url, index) in modelValue" :key="url + index" class="lb-uploader__item">
        <image class="lb-uploader__img" :src="url" mode="aspectFill" @tap="preview(index)" />
        <view class="lb-uploader__remove" @tap.stop="remove(index)">
          <lb-icon name="close" :size="22" color="#FFFFFF" />
        </view>
        <view v-if="index === 0 && firstLabel" class="lb-uploader__first">{{ firstLabel }}</view>
      </view>
      <view v-if="modelValue.length < max" class="lb-uploader__add" @tap="choose">
        <lb-icon name="camera" :size="42" color="#B7AFA4" />
        <text class="lb-uploader__add-text">{{ addText }}</text>
        <text class="lb-uploader__count">{{ modelValue.length }}/{{ max }}</text>
      </view>
    </view>
    <text v-if="tip" class="lb-uploader__tip">{{ tip }}</text>
  </view>
</template>

<script setup>
import { assetUrl, upload } from '@/utils/request'

const props = defineProps({
  modelValue: { type: Array, default: () => [] },
  max: { type: Number, default: 9 },
  addText: { type: String, default: '添加图片' },
  firstLabel: { type: String, default: '' },
  tip: { type: String, default: '' }
})

const emit = defineEmits(['update:modelValue', 'change'])

function update(list) {
  emit('update:modelValue', list)
  emit('change', list)
}

async function uploadOne(path) {
  const data = await upload(path)
  return assetUrl(data.url)
}

async function choose() {
  const remain = props.max - props.modelValue.length
  if (remain <= 0) {
    uni.showToast({ title: `最多上传 ${props.max} 张`, icon: 'none' })
    return
  }
  uni.chooseImage({
    count: remain,
    sizeType: ['compressed'],
    sourceType: ['album', 'camera'],
    success: async (res) => {
      uni.showLoading({ title: '上传中…', mask: true })
      const urls = []
      for (const path of res.tempFilePaths) {
        try {
          urls.push(await uploadOne(path))
        } catch (err) {
          urls.push(path)
          uni.showToast({ title: err.message, icon: 'none' })
        }
      }
      uni.hideLoading()
      update([...props.modelValue, ...urls].slice(0, props.max))
    }
  })
}

function remove(index) {
  const list = [...props.modelValue]
  list.splice(index, 1)
  update(list)
}

function preview(index) {
  uni.previewImage({
    urls: props.modelValue,
    current: props.modelValue[index]
  })
}
</script>

<style lang="scss" scoped>
.lb-uploader {
  &__grid {
    display: flex;
    flex-wrap: wrap;
    gap: 16rpx;
  }

  &__item,
  &__add {
    position: relative;
    width: 196rpx;
    height: 196rpx;
    border-radius: $radius-md;
    overflow: hidden;
    background: $color-surface-alt;
  }

  &__img {
    width: 100%;
    height: 100%;
  }

  &__remove {
    position: absolute;
    top: 8rpx;
    right: 8rpx;
    width: 40rpx;
    height: 40rpx;
    border-radius: 50%;
    background: rgba(27, 22, 17, 0.55);
    display: flex;
    align-items: center;
    justify-content: center;
  }

  &__first {
    position: absolute;
    left: 0;
    bottom: 0;
    padding: 6rpx 14rpx;
    font-size: 20rpx;
    color: #fff;
    background: rgba(27, 22, 17, 0.55);
    border-top-right-radius: $radius-sm;
  }

  &__add {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 6rpx;
    border: 2rpx dashed $color-line-strong;
  }

  &__add-text {
    font-size: 22rpx;
    color: $color-muted;
  }

  &__count {
    font-size: 20rpx;
    color: $color-faint;
  }

  &__tip {
    display: block;
    margin-top: 14rpx;
    font-size: 22rpx;
    color: $color-faint;
    line-height: 1.6;
  }
}
</style>
