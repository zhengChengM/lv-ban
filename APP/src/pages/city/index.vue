<template>
  <view class="page" :style="themeVars">
    <view class="search">
      <lb-icon name="search" :size="30" color="#8C847A" />
      <input
        v-model="keyword"
        name="citySearch"
        class="search__input"
        placeholder="搜索城市名称或拼音"
        placeholder-class="search__placeholder"
        confirm-type="search"
      />
      <view v-if="keyword" class="search__clear" @tap="keyword = ''">
        <lb-icon name="close" :size="20" color="#8C847A" />
      </view>
    </view>

    <view class="location-card">
      <view class="location-card__icon">
        <lb-icon name="location" :size="34" color="var(--brand-primary)" />
      </view>
      <view class="location-card__body">
        <text class="location-card__label">当前定位</text>
        <text class="location-card__city">{{ located ? `${appStore.city}市` : '定位未开启' }}</text>
      </view>
      <lb-button v-if="!located" variant="soft" size="sm" @tap="relocate">开启定位</lb-button>
      <text v-else class="location-card__refresh" @tap="relocate">重新定位</text>
    </view>

    <view v-if="recent.length" class="block">
      <text class="block__title">最近访问</text>
      <view class="chips">
        <view v-for="name in recent" :key="name" class="chip" @tap="select(name)">
          <text>{{ name }}</text>
        </view>
      </view>
    </view>

    <view v-if="!keyword" class="block">
      <text class="block__title">热门城市</text>
      <view class="hot-grid">
        <view
          v-for="item in hotCities"
          :key="item.name"
          class="hot-item"
          :class="{ 'is-active': item.name === appStore.city }"
          @tap="select(item.name)"
        >
          <text class="hot-item__name">{{ item.name }}</text>
          <text class="hot-item__desc">{{ keyOf(item.name) }}</text>
        </view>
      </view>
    </view>

    <view class="groups">
      <view v-for="group in groups" :id="`letter-${group.letter}`" :key="group.letter" class="group">
        <text class="group__letter">{{ group.letter }}</text>
        <view class="group__list">
          <view
            v-for="item in group.list"
            :key="item.name"
            class="group__item"
            :class="{ 'is-active': item.name === appStore.city }"
            @tap="select(item.name)"
          >
            <text>{{ item.name }}</text>
            <lb-icon v-if="item.name === appStore.city" name="check" :size="28" color="var(--brand-primary)" />
          </view>
        </view>
      </view>
      <lb-empty v-if="!groups.length" icon="search" title="没有找到这个城市" desc="试试其他关键词，或直接浏览热门城市" />
    </view>

    <view v-if="!keyword" class="index">
      <text v-for="group in groups" :key="group.letter" class="index__item" @tap="scrollTo(group.letter)">
        {{ group.letter }}
      </text>
    </view>
  </view>
</template>

<script setup>
import { computed, ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { appStore, themeVars, setCity, detectLocation } from '@/store/app'
import { citiesStore, loadCities } from '@/store/catalog'
import { toast } from '@/utils/format'

const RECENT_KEY = 'lvban_recent_cities'
const keyword = ref('')
const located = computed(() => appStore.located)

const recent = ref(uni.getStorageSync(RECENT_KEY) || [])

const cityList = computed(() => citiesStore.list)

onLoad(() => {
  if (!citiesStore.list.length) loadCities().catch(() => {})
})

const hotCities = computed(() => cityList.value.filter((item) => item.hot))
const hotKeys = { 成都: '烟火与茶', 重庆: '山城夜色', 杭州: '湖光与茶事', 大理: '苍山洱海', 厦门: '海风小岛', 西安: '古城旧梦', 三亚: '海岸线', 苏州: '园林慢行' }
const keyOf = (name) => hotKeys[name] || '本地人带路'

const filtered = computed(() => {
  const value = keyword.value.trim().toLowerCase()
  if (!value) return cityList.value
  return cityList.value.filter((item) => item.name.includes(value) || item.pinyin.includes(value))
})

const groups = computed(() => {
  const map = {}
  filtered.value.forEach((item) => {
    if (!map[item.letter]) map[item.letter] = []
    map[item.letter].push(item)
  })
  return Object.keys(map)
    .sort()
    .map((letter) => ({
      letter,
      list: map[letter].sort((a, b) => a.pinyin.localeCompare(b.pinyin))
    }))
})

function select(name) {
  setCity(name)
  const list = [name, ...recent.value.filter((item) => item !== name)].slice(0, 5)
  recent.value = list
  uni.setStorageSync(RECENT_KEY, list)
  uni.showToast({ title: `已切换到${name}`, icon: 'none' })
  setTimeout(() => uni.navigateBack(), 300)
}

function relocate() {
  uni.showLoading({ title: '定位中…' })
  detectLocation().then((ok) => {
    uni.hideLoading()
    if (ok) {
      toast('定位成功，已切换到当前城市')
    } else {
      toast('未获取到定位，请检查系统定位权限')
    }
  })
}

function scrollTo(letter) {
  uni.pageScrollTo({
    selector: `#letter-${letter}`,
    duration: 260,
    offsetTop: -20
  })
}
</script>

<style lang="scss" scoped>
.page {
  padding: 20rpx 32rpx 80rpx;
}

.search {
  display: flex;
  align-items: center;
  gap: 12rpx;
  height: 84rpx;
  padding: 0 24rpx;
  border-radius: $radius-pill;
  background: $color-surface;
  box-shadow: $shadow-card;

  &__input {
    flex: 1;
    font-size: 26rpx;
    color: $color-ink;
  }

  &__placeholder {
    color: $color-faint;
    font-size: 25rpx;
  }

  &__clear {
    padding: 6rpx;
  }
}

.location-card {
  display: flex;
  align-items: center;
  gap: 16rpx;
  margin-top: 24rpx;
  padding: 24rpx;
  border-radius: $radius-lg;
  background: linear-gradient(135deg, var(--brand-soft, #fdeee8), #ffffff 75%);
  border: 1rpx solid rgba(232, 96, 60, 0.08);

  &__icon {
    width: 68rpx;
    height: 68rpx;
    border-radius: 50%;
    background: #ffffff;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 6rpx 18rpx rgba(72, 52, 34, 0.06);
  }

  &__body {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 4rpx;
  }

  &__label {
    font-size: 21rpx;
    color: $color-muted;
  }

  &__city {
    font-size: 31rpx;
    font-weight: 700;
    color: $color-ink;
  }

  &__refresh {
    font-size: 22rpx;
    color: var(--brand-primary);
  }
}

.block {
  margin-top: 40rpx;

  &__title {
    font-size: 26rpx;
    font-weight: 700;
    color: $color-ink;
  }
}

.chips {
  display: flex;
  flex-wrap: wrap;
  gap: 14rpx;
  margin-top: 18rpx;
}

.chip {
  height: 58rpx;
  padding: 0 26rpx;
  border-radius: $radius-pill;
  background: $color-surface;
  border: 1rpx solid $color-line;
  font-size: 23rpx;
  line-height: 56rpx;
  color: $color-ink-2;
}

.hot-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 16rpx;
  margin-top: 18rpx;
}

.hot-item {
  width: calc((100% - 48rpx) / 4);
  padding: 20rpx 8rpx;
  border-radius: $radius-md;
  background: $color-surface;
  border: 1rpx solid rgba(238, 232, 224, 0.9);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6rpx;

  &__name {
    font-size: 26rpx;
    font-weight: 600;
    color: $color-ink;
  }

  &__desc {
    font-size: 17rpx;
    color: $color-faint;
    transform: scale(0.94);
  }

  &.is-active {
    background: var(--brand-primary);
    border-color: var(--brand-primary);

    .hot-item__name,
    .hot-item__desc {
      color: #fff;
    }
  }
}

.groups {
  margin-top: 40rpx;
}

.group {
  margin-bottom: 12rpx;

  &__letter {
    display: block;
    padding: 14rpx 4rpx;
    font-size: 22rpx;
    font-weight: 700;
    color: var(--brand-primary);
    letter-spacing: 2rpx;
  }

  &__list {
    background: $color-surface;
    border-radius: $radius-md;
    padding: 0 22rpx;
  }

  &__item {
    display: flex;
    align-items: center;
    justify-content: space-between;
    height: 88rpx;
    font-size: 27rpx;
    color: $color-ink-2;
    border-bottom: 1rpx solid $color-line;

    &:last-child {
      border-bottom: none;
    }

    &.is-active {
      color: var(--brand-primary);
      font-weight: 600;
    }
  }
}

.index {
  position: fixed;
  right: 6rpx;
  top: 50%;
  transform: translateY(-50%);
  display: flex;
  flex-direction: column;
  gap: 2rpx;
  padding: 8rpx 4rpx;
  border-radius: $radius-pill;
  background: rgba(255, 255, 255, 0.8);

  &__item {
    font-size: 17rpx;
    color: $color-muted;
    text-align: center;
    padding: 3rpx 8rpx;
    line-height: 1.1;
  }
}
</style>
