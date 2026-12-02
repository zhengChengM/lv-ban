<template>
  <view class="page" :style="themeVars">
    <view v-if="post" class="article">
      <view class="author">
        <lb-avatar :src="post.author.avatar" :name="post.author.name" :size="80" />
        <view class="author__info">
          <view class="author__row">
            <text class="author__name">{{ post.author.name }}</text>
            <view v-if="post.author.role === '地陪'" class="author__badge">
              <lb-icon name="shield" :size="20" color="var(--brand-primary)" />
              <text>认证地陪</text>
            </view>
            <text v-else class="author__badge author__badge--tourist">游客</text>
          </view>
          <text class="author__meta">{{ post.location || post.city }} · {{ timeAgo(post.time) }}</text>
        </view>
        <view class="author__follow" @tap="follow">
          <text>关注</text>
        </view>
      </view>

      <text class="content">{{ post.content }}</text>

      <view class="images">
        <image
          v-for="(src, index) in post.images"
          :key="index"
          class="images__item"
          :src="src"
          mode="widthFix"
          @tap="preview(index)"
        />
      </view>

      <view v-if="post.location" class="location" @tap="openLocation">
        <lb-icon name="location" :size="26" color="var(--brand-primary)" />
        <text class="location__text">{{ post.location }}</text>
        <lb-icon name="chevron-right" :size="22" color="#B7AFA4" />
      </view>

      <view v-if="goods" class="goods" @tap="goGoods">
        <image class="goods__cover" :src="goods.cover" mode="aspectFill" />
        <view class="goods__body">
          <text class="goods__type">{{ goods.type }} · {{ goods.duration }}</text>
          <text class="goods__title">{{ goods.title }}</text>
          <view class="goods__bottom">
            <view class="goods__price">
              <text class="currency">¥</text>
              <text>{{ goods.price }}</text>
              <text class="unit">{{ goods.unit }}</text>
            </view>
            <view class="goods__btn">查看服务</view>
          </view>
        </view>
      </view>

      <view class="stats">
        <text>{{ post.likes }} 人喜欢</text>
        <text>{{ commentCount }} 条评论</text>
        <text class="stats__report" @tap="reportPost">举报</text>
      </view>
    </view>

    <view v-if="post" class="comments">
      <view class="comments__head">
        <text class="comments__title">评论</text>
        <text class="comments__count">{{ commentCount }}</text>
      </view>
      <view v-if="!post.comments.length" class="comments__empty">还没有评论，来聊两句</view>
      <view v-for="comment in post.comments" :key="comment.id" class="comment">
        <lb-avatar :src="comment.avatar" :name="comment.user" :size="64" />
        <view class="comment__body">
          <text class="comment__name">{{ comment.user }}</text>
          <text class="comment__content">{{ comment.content }}</text>
          <view class="comment__meta">
            <text>{{ timeAgo(comment.time) }}</text>
            <text class="comment__reply" @tap="startReply(comment.id, comment.user)">回复</text>
          </view>
          <view v-if="comment.replies.length" class="replies">
            <view v-for="reply in comment.replies" :key="reply.id" class="reply">
              <text class="reply__name">{{ reply.user }}</text>
              <text v-if="reply.replyTo" class="reply__to"> 回复 {{ reply.replyTo }}</text>
              <text class="reply__text">：{{ reply.content }}</text>
            </view>
          </view>
        </view>
      </view>
    </view>

    <lb-empty v-if="!post" icon="compass" title="这条动态不在了" desc="可能已被发布者删除" action="返回社区" @action="back" />

    <view class="bottom-space" />

    <view v-if="post" class="bar">
      <view class="bar__input" @tap="openInput()">
        <lb-icon name="edit" :size="26" color="#8C847A" />
        <text>{{ replyTarget ? `回复 @${replyTarget.user}` : '说点什么…' }}</text>
      </view>
      <view class="bar__action" @tap="like">
        <lb-icon :name="post.liked ? 'heart-fill' : 'heart'" :size="34" :color="post.liked ? '#E8603C' : '#4B453D'" />
        <text :class="{ 'is-liked': post.liked }">{{ post.likes }}</text>
      </view>
      <view class="bar__action" @tap="share">
        <lb-icon name="share" :size="32" color="#4B453D" />
      </view>
    </view>

    <view v-if="inputVisible" class="input-pop">
      <view class="input-pop__mask" @tap="closeInput" />
      <view class="input-pop__panel">
        <input
          v-model="draft"
          name="comment"
          class="input-pop__field"
          :focus="inputVisible"
          :placeholder="replyTarget ? `回复 @${replyTarget.user}` : '说点什么…'"
          confirm-type="send"
          :adjust-position="true"
          @confirm="send"
        />
        <lb-button size="sm" :disabled="!draft.trim()" @tap="send">发送</lb-button>
      </view>
    </view>
  </view>
</template>

<script setup>
import { computed, ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { themeVars } from '@/store/app'
import { findPost, loadPost, toggleLike, addComment } from '@/store/community'
import { findGoods } from '@/store/goods'
import { userStore } from '@/store/user'
import { timeAgo, toast } from '@/utils/format'
import { post as requestPost } from '@/utils/request'

function reportPost() {
  if (!post.value) return
  uni.showModal({
    title: '举报内容',
    content: '确认举报这条动态？运营会尽快核实处理。',
    confirmColor: '#E8603C',
    success: async (res) => {
      if (!res.confirm) return
      try {
        await requestPost(`/api/posts/${post.value.id}/report`, { reason: '用户举报：内容涉嫌违规' })
        toast('已提交举报，感谢你的反馈')
      } catch (error) {
        toast(error.message)
      }
    }
  })
}

const postId = ref('')
const inputVisible = ref(false)
const draft = ref('')
const replyTarget = ref(null)

onLoad(async (options) => {
  postId.value = options.id || ''
  if (!postId.value) return
  try {
    await loadPost(postId.value)
  } catch (err) {
    toast(err.message)
  }
})

const post = computed(() => findPost(postId.value))

const goods = computed(() => {
  if (!post.value || !post.value.goodsId) return null
  return findGoods(post.value.goodsId)
})

const commentCount = computed(() => {
  if (!post.value) return 0
  return post.value.comments.reduce((sum, item) => sum + 1 + (item.replies ? item.replies.length : 0), 0)
})

const cityCoords = {
  成都: { latitude: 30.657, longitude: 104.083 },
  杭州: { latitude: 30.245, longitude: 120.15 },
  大理: { latitude: 25.606, longitude: 100.267 }
}

function preview(index) {
  uni.previewImage({ urls: post.value.images, current: post.value.images[index] })
}

function openLocation() {
  const coord = cityCoords[post.value.city] || cityCoords['成都']
  uni.openLocation({
    ...coord,
    name: post.value.location,
    address: post.value.location,
    fail: () => toast('当前环境不支持打开地图')
  })
}

function goGoods() {
  uni.navigateTo({ url: `/pages/goods/detail?id=${goods.value.id}` })
}

function follow() {
  toast('已关注，新的旅行片段会出现在你的动态里')
}

async function like() {
  if (!userStore.loggedIn) {
    uni.navigateTo({ url: '/pages/login/index' })
    return
  }
  try {
    await toggleLike(postId.value)
  } catch (err) {
    toast(err.message)
  }
}

function share() {
  toast('已生成分享卡片')
}

function openInput(target = null) {
  if (!userStore.loggedIn) {
    uni.navigateTo({ url: '/pages/login/index' })
    return
  }
  replyTarget.value = target
  inputVisible.value = true
}

function closeInput() {
  inputVisible.value = false
  replyTarget.value = null
}

function startReply(commentId, user) {
  openInput({ commentId, user })
}

async function send() {
  const content = draft.value.trim()
  if (!content) return
  try {
    await addComment(postId.value, content, replyTarget.value)
    draft.value = ''
    inputVisible.value = false
    replyTarget.value = null
    toast('评论已发布')
  } catch (err) {
    toast(err.message)
  }
}

function back() {
  uni.navigateBack()
}
</script>

<style lang="scss" scoped>
.page {
  padding: 24rpx 0 0;
}

.article {
  margin: 0 24rpx;
  padding: 30rpx 28rpx 20rpx;
  border-radius: $radius-lg;
  background: $color-surface;
  box-shadow: $shadow-card;
}

.author {
  display: flex;
  align-items: center;
  gap: 18rpx;

  &__info {
    flex: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 4rpx;
  }

  &__row {
    display: flex;
    align-items: center;
    gap: 10rpx;
  }

  &__name {
    font-size: 30rpx;
    font-weight: 700;
    color: $color-ink;
  }

  &__badge {
    display: flex;
    align-items: center;
    gap: 4rpx;
    height: 34rpx;
    padding: 0 12rpx;
    border-radius: $radius-pill;
    background: var(--brand-soft, #fdeee8);
    color: var(--brand-primary);
    font-size: 19rpx;

    &--tourist {
      background: #f2eee8;
      color: $color-muted;
    }
  }

  &__meta {
    font-size: 22rpx;
    color: $color-faint;
  }

  &__follow {
    height: 56rpx;
    padding: 0 26rpx;
    border-radius: $radius-pill;
    border: 1.5rpx solid var(--brand-tint, #f8d5c7);
    color: var(--brand-primary);
    font-size: 23rpx;
    line-height: 53rpx;
    font-weight: 500;
  }
}

.content {
  display: block;
  margin-top: 22rpx;
  font-size: 30rpx;
  line-height: 1.72;
  color: $color-ink;
  white-space: pre-wrap;
}

.images {
  display: flex;
  flex-direction: column;
  gap: 14rpx;
  margin-top: 22rpx;

  &__item {
    width: 100%;
    border-radius: $radius-md;
    background: $color-surface-alt;
  }
}

.location {
  display: flex;
  align-items: center;
  gap: 8rpx;
  margin-top: 22rpx;
  padding: 18rpx 20rpx;
  border-radius: $radius-md;
  background: $color-surface-alt;

  &__text {
    flex: 1;
    font-size: 23rpx;
    color: $color-ink-2;
  }
}

.goods {
  display: flex;
  gap: 18rpx;
  margin-top: 22rpx;
  padding: 16rpx;
  border-radius: $radius-md;
  border: 1rpx solid var(--brand-tint, #f8d5c7);
  background: var(--brand-soft, #fdeee8);

  &__cover {
    width: 140rpx;
    height: 140rpx;
    border-radius: 16rpx;
    flex-shrink: 0;
  }

  &__body {
    flex: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }

  &__type {
    font-size: 19rpx;
    color: var(--brand-primary);
  }

  &__title {
    font-size: 26rpx;
    font-weight: 600;
    color: $color-ink;
  }

  &__bottom {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  &__price {
    color: var(--brand-primary);
    font-size: 30rpx;
    font-weight: 700;

    .currency {
      font-size: 20rpx;
    }

    .unit {
      font-size: 18rpx;
      color: $color-muted;
      font-weight: 400;
    }
  }

  &__btn {
    height: 46rpx;
    padding: 0 18rpx;
    border-radius: $radius-pill;
    background: var(--brand-primary);
    color: #fff;
    font-size: 21rpx;
    line-height: 46rpx;
  }
}

.stats {
  display: flex;
  gap: 28rpx;
  margin-top: 24rpx;
  padding-top: 18rpx;
  border-top: 1rpx solid $color-line;
  font-size: 22rpx;
  color: $color-faint;
}

.comments {
  margin: 24rpx 24rpx 0;
  padding: 28rpx;
  border-radius: $radius-lg;
  background: $color-surface;
  box-shadow: $shadow-card;

  &__head {
    display: flex;
    align-items: baseline;
    gap: 8rpx;
  }

  &__title {
    font-size: 32rpx;
    font-weight: 700;
    color: $color-ink;
  }

  &__count {
    font-size: 22rpx;
    color: $color-faint;
  }

  &__empty {
    padding: 50rpx 0 30rpx;
    text-align: center;
    font-size: 23rpx;
    color: $color-faint;
  }
}

.comment {
  display: flex;
  gap: 16rpx;
  padding: 26rpx 0;
  border-bottom: 1rpx solid $color-line;

  &:last-child {
    border-bottom: none;
    padding-bottom: 8rpx;
  }

  &__body {
    flex: 1;
    min-width: 0;
  }

  &__name {
    display: block;
    font-size: 24rpx;
    font-weight: 600;
    color: $color-ink-2;
  }

  &__content {
    display: block;
    margin-top: 8rpx;
    font-size: 26rpx;
    line-height: 1.65;
    color: $color-ink;
  }

  &__meta {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-top: 10rpx;
    font-size: 21rpx;
    color: $color-faint;
  }

  &__reply {
    color: $color-muted;
    font-weight: 500;
  }
}

.replies {
  margin-top: 14rpx;
  padding: 16rpx 18rpx;
  border-radius: $radius-md;
  background: $color-surface-alt;
  display: flex;
  flex-direction: column;
  gap: 10rpx;
}

.reply {
  font-size: 23rpx;
  line-height: 1.6;
  color: $color-ink-2;

  &__name {
    font-weight: 600;
    color: var(--brand-deep);
  }

  &__to {
    color: $color-muted;
  }

  &__text {
    color: $color-ink-2;
  }
}

.bottom-space {
  height: 150rpx;
}

.bar {
  position: fixed;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 70;
  display: flex;
  align-items: center;
  gap: 22rpx;
  padding: 16rpx 24rpx;
  background: rgba(255, 255, 255, 0.97);
  backdrop-filter: blur(18rpx);
  box-shadow: 0 -8rpx 30rpx rgba(72, 52, 34, 0.06);
  @include safe-bottom(16rpx);

  &__input {
    flex: 1;
    display: flex;
    align-items: center;
    gap: 10rpx;
    height: 72rpx;
    padding: 0 24rpx;
    border-radius: $radius-pill;
    background: $color-surface-alt;
    font-size: 23rpx;
    color: $color-faint;
  }

  &__action {
    display: flex;
    align-items: center;
    gap: 6rpx;
    font-size: 22rpx;
    color: $color-muted;

    .is-liked {
      color: var(--brand-primary);
    }
  }
}

.input-pop {
  position: fixed;
  top: 0;
  right: 0;
  bottom: 0;
  left: 0;
  z-index: 800;
  display: flex;
  flex-direction: column;
  justify-content: flex-end;

  &__mask {
    position: absolute;
    top: 0;
    right: 0;
    bottom: 0;
    left: 0;
    background: rgba(28, 23, 18, 0.3);
  }

  &__panel {
    position: relative;
    display: flex;
    align-items: center;
    gap: 16rpx;
    padding: 20rpx 24rpx;
    background: #fff;
    @include safe-bottom(20rpx);
  }

  &__field {
    flex: 1;
    height: 76rpx;
    padding: 0 24rpx;
    border-radius: $radius-pill;
    background: $color-surface-alt;
    font-size: 26rpx;
    color: $color-ink;
  }
}
</style>
