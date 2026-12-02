<template>
  <view class="page" :style="themeVars">
    <view class="bar">
      <view class="bar__back" @tap="back">
        <lb-icon name="chevron-left" :size="38" color="#4B453D" />
      </view>
      <view class="bar__field">
        <lb-icon name="search" :size="28" color="#8C847A" />
        <input
          v-model="keyword"
          class="bar__input"
          confirm-type="search"
          placeholder="搜城市、玩法、地陪"
          placeholder-class="bar__ph"
          @confirm="submit"
        />
        <view v-if="keyword" class="bar__clear" @tap="keyword = ''">
          <lb-icon name="close" :size="22" color="#B7AFA4" />
        </view>
      </view>
      <text class="bar__action" @tap="submit">搜索</text>
    </view>

    <block v-if="!searched">
      <view v-if="history.length" class="panel">
        <view class="panel__head">
          <text class="panel__title">搜索历史</text>
          <text class="panel__clear" @tap="clearHistory">清空</text>
        </view>
        <view class="chips">
          <view v-for="word in history" :key="word" class="chip" @tap="searchWord(word)">{{ word }}</view>
        </view>
      </view>

      <view v-if="hotWords.length" class="panel">
        <view class="panel__head">
          <text class="panel__title">热门城市</text>
        </view>
        <view class="chips">
          <view v-for="word in hotWords" :key="word" class="chip chip--hot" @tap="searchWord(word)">{{ word }}</view>
        </view>
      </view>
    </block>

    <block v-else>
      <view v-if="loading" class="loading">
        <text>正在搜索…</text>
      </view>

      <view v-else-if="!total" class="empty">
        <lb-empty icon="search" title="没有找到相关内容" desc="换个关键词试试，比如城市名或玩法类型" />
      </view>

      <view v-else class="results">
        <view v-if="result.cities.length" class="group">
          <text class="group__title">城市 · {{ result.cities.length }}</text>
          <view class="chips">
            <view v-for="item in result.cities" :key="item.id" class="chip chip--hot" @tap="chooseCity(item)">
              {{ item.name }}
            </view>
          </view>
        </view>

        <view v-if="result.guides.length" class="group">
          <text class="group__title">地陪 · {{ result.guides.length }}</text>
          <view
            v-for="item in result.guides"
            :key="item.id"
            class="guide"
            @tap="openGuide(item.id)"
          >
            <lb-avatar :src="item.avatar" :name="item.name" :size="92" />
            <view class="guide__body">
              <view class="guide__top">
                <text class="guide__name">{{ item.name }}</text>
                <lb-tag type="soft" size="sm">{{ item.city }}</lb-tag>
              </view>
              <view class="guide__meta">
                <lb-icon name="star-fill" :size="20" color="#DFA54C" />
                <text>{{ item.rating }} · {{ item.reviews }} 条评价 · {{ item.serviceCount }} 个服务</text>
              </view>
              <text class="guide__slogan">{{ item.slogan }}</text>
            </view>
          </view>
        </view>

        <view v-if="result.goods.length" class="group">
          <text class="group__title">服务 · {{ result.goods.length }}</text>
          <view class="sorts">
            <view
              v-for="item in sortOptions"
              :key="item.key"
              class="sort"
              :class="{ 'is-active': sortKey === item.key }"
              @tap="sortKey = item.key"
            >
              {{ item.label }}
            </view>
          </view>
          <view
            v-for="item in sortedGoods"
            :key="item.id"
            class="goods"
            @tap="openGoods(item.id)"
          >
            <image class="goods__cover" :src="item.cover" mode="aspectFill" />
            <view class="goods__body">
              <text class="goods__title">{{ item.title }}</text>
              <view class="goods__tags">
                <lb-tag v-for="tag in item.tags.slice(0, 2)" :key="tag" type="outline" size="sm">{{ tag }}</lb-tag>
              </view>
              <view class="goods__foot">
                <text class="goods__price">¥{{ item.price }}<text class="goods__unit">{{ item.unit }}</text></text>
                <text class="goods__sold">已售 {{ item.sold }}</text>
              </view>
            </view>
          </view>
        </view>
      </view>
    </block>

    <view class="bottom-space" />
  </view>
</template>

<script setup>
import { computed, ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { appStore, themeVars, setCity } from '@/store/app'
import { get } from '@/utils/request'
import { toast } from '@/utils/format'

const HISTORY_KEY = 'lvban_search_history'
const HISTORY_LIMIT = 10

const keyword = ref('')
const searched = ref(false)
const loading = ref(false)
const result = ref({ cities: [], guides: [], goods: [] })
const history = ref(uni.getStorageSync(HISTORY_KEY) || [])
const hotWords = ref([])

const total = computed(
  () => result.value.cities.length + result.value.guides.length + result.value.goods.length
)

const sortKey = ref('default')
const sortOptions = [
  { key: 'default', label: '推荐' },
  { key: 'price', label: '价格' },
  { key: 'sales', label: '销量' },
  { key: 'rating', label: '评分' }
]

const sortedGoods = computed(() => {
  const list = [...result.value.goods]
  if (sortKey.value === 'price') return list.sort((a, b) => a.price - b.price)
  if (sortKey.value === 'sales') return list.sort((a, b) => b.sold - a.sold)
  if (sortKey.value === 'rating') return list.sort((a, b) => b.rating - a.rating)
  return list
})

onLoad(async () => {
  try {
    const list = await get('/api/cities', { hot: 1 })
    hotWords.value = (Array.isArray(list) ? list : []).map((item) => item.name).slice(0, 8)
  } catch (error) {
    hotWords.value = []
  }
})

function saveHistory(word) {
  const next = [word, ...history.value.filter((item) => item !== word)].slice(0, HISTORY_LIMIT)
  history.value = next
  uni.setStorageSync(HISTORY_KEY, next)
}

function clearHistory() {
  history.value = []
  uni.removeStorageSync(HISTORY_KEY)
}

async function searchWord(word) {
  keyword.value = word
  await submit()
}

async function submit() {
  const word = keyword.value.trim()
  if (!word) {
    toast('请输入关键词')
    return
  }
  saveHistory(word)
  loading.value = true
  searched.value = true
  try {
    result.value = await get('/api/search', { keyword: word })
  } catch (error) {
    toast(error.message)
    result.value = { cities: [], guides: [], goods: [] }
  } finally {
    loading.value = false
  }
}

function chooseCity(item) {
  setCity(item.name)
  toast(`已切换到${item.name}`)
  uni.switchTab({ url: '/pages/index/index' })
}

function openGuide(id) {
  uni.navigateTo({ url: `/pages/guide/detail?id=${id}` })
}

function openGoods(id) {
  uni.navigateTo({ url: `/pages/goods/detail?id=${id}` })
}

function back() {
  uni.navigateBack()
}
</script>

<style lang="scss" scoped>
.page {
  padding: 0 32rpx;
}

.bar {
  display: flex;
  align-items: center;
  gap: 16rpx;
  padding: calc(var(--status-bar-height) + 16rpx) 0 16rpx;

  &__back {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 56rpx;
    height: 56rpx;
    flex-shrink: 0;
  }

  &__field {
    flex: 1;
    display: flex;
    align-items: center;
    gap: 10rpx;
    height: 76rpx;
    padding: 0 22rpx;
    border-radius: $radius-pill;
    background: $color-surface;
    box-shadow: $shadow-card;
  }

  &__input {
    flex: 1;
    font-size: 26rpx;
    color: $color-ink;
  }

  &__ph {
    color: $color-faint;
    font-size: 24rpx;
  }

  &__clear {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 36rpx;
    height: 36rpx;
  }

  &__action {
    flex-shrink: 0;
    font-size: 26rpx;
    font-weight: 600;
    color: var(--brand-primary);
  }
}

.panel {
  margin-top: 22rpx;
  padding: 24rpx;
  border-radius: $radius-lg;
  background: $color-surface;
  box-shadow: $shadow-card;

  &__head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 18rpx;
  }

  &__title {
    font-size: 25rpx;
    font-weight: 700;
    color: $color-ink;
  }

  &__clear {
    font-size: 21rpx;
    color: $color-faint;
  }
}

.chips {
  display: flex;
  flex-wrap: wrap;
  gap: 14rpx;
}

.chip {
  padding: 12rpx 26rpx;
  border-radius: $radius-pill;
  background: $color-surface-alt;
  font-size: 23rpx;
  color: $color-ink-2;

  &--hot {
    background: var(--brand-soft, #fdeee8);
    color: var(--brand-primary);
  }
}

.loading {
  padding: 80rpx 0;
  text-align: center;
  font-size: 23rpx;
  color: $color-faint;
}

.empty {
  margin-top: 40rpx;
}

.results {
  margin-top: 12rpx;
}

.group {
  margin-top: 26rpx;

  &__title {
    display: block;
    margin-bottom: 16rpx;
    font-size: 23rpx;
    font-weight: 700;
    color: $color-muted;
    letter-spacing: 1rpx;
  }
}

.sorts {
  display: flex;
  gap: 12rpx;
  margin-bottom: 16rpx;
}

.sort {
  padding: 8rpx 22rpx;
  border-radius: $radius-pill;
  background: $color-surface;
  font-size: 21rpx;
  color: $color-muted;

  &.is-active {
    background: var(--brand-soft, #fdeee8);
    color: var(--brand-primary);
    font-weight: 600;
  }
}

.guide {
  display: flex;
  gap: 18rpx;
  padding: 22rpx;
  margin-bottom: 16rpx;
  border-radius: $radius-lg;
  background: $color-surface;
  box-shadow: $shadow-card;

  &__body {
    flex: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 8rpx;
  }

  &__top {
    display: flex;
    align-items: center;
    gap: 12rpx;
  }

  &__name {
    font-size: 28rpx;
    font-weight: 700;
    color: $color-ink;
  }

  &__meta {
    display: flex;
    align-items: center;
    gap: 6rpx;
    font-size: 20rpx;
    color: $color-muted;
  }

  &__slogan {
    font-size: 21rpx;
    color: $color-faint;
    overflow: hidden;
    white-space: nowrap;
    text-overflow: ellipsis;
  }
}

.goods {
  display: flex;
  gap: 18rpx;
  padding: 18rpx;
  margin-bottom: 16rpx;
  border-radius: $radius-lg;
  background: $color-surface;
  box-shadow: $shadow-card;

  &__cover {
    width: 176rpx;
    height: 136rpx;
    border-radius: $radius-md;
    background: $color-surface-alt;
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
    font-size: 25rpx;
    font-weight: 600;
    color: $color-ink;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
  }

  &__tags {
    display: flex;
    gap: 8rpx;
    flex-wrap: wrap;
  }

  &__foot {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    margin-top: auto;
  }

  &__price {
    font-size: 30rpx;
    font-weight: 800;
    color: var(--brand-primary);
  }

  &__unit {
    font-size: 19rpx;
    font-weight: 400;
    color: $color-faint;
  }

  &__sold {
    font-size: 19rpx;
    color: $color-faint;
  }
}

.bottom-space {
  height: 60rpx;
}
</style>
