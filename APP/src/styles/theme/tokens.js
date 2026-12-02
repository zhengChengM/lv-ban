/**
 * 旅伴 · 主题风格统一配置（唯一数据源）
 * ---------------------------------------------------------------
 * 所有品牌色、中性色、圆角、间距、字号、阴影都在这里维护。
 * 皮肤切换只需新增一个 skin；SCSS 中的变量见 variables.scss（保持同步）。
 */

// 可选皮肤：影响主色、渐变、投影，中性色保持不变
export const skins = {
  coral: {
    key: 'coral',
    name: '暖阳珊瑚',
    desc: '热情、在地、有烟火气',
    primary: '#E8603C',
    deep: '#C64A2A',
    soft: '#FDEEE8',
    tint: '#F8D5C7',
    gradient: 'linear-gradient(135deg, #F89B70 0%, #E8603C 55%, #D14A2A 100%)',
    shadow: '0 18rpx 44rpx rgba(200, 74, 42, 0.22)'
  },
  sea: {
    key: 'sea',
    name: '海盐青',
    desc: '克制、清透、沿海公路',
    primary: '#1F8A7D',
    deep: '#146A60',
    soft: '#E8F4F1',
    tint: '#CDE8E2',
    gradient: 'linear-gradient(135deg, #4FB8A7 0%, #1F8A7D 55%, #146A60 100%)',
    shadow: '0 18rpx 44rpx rgba(20, 106, 96, 0.22)'
  },
  plum: {
    key: 'plum',
    name: '暮山紫',
    desc: '安静、黄昏、山野晚风',
    primary: '#6E54A8',
    deep: '#563F8C',
    soft: '#F0EBFA',
    tint: '#DDD2F2',
    gradient: 'linear-gradient(135deg, #9B84D4 0%, #6E54A8 55%, #563F8C 100%)',
    shadow: '0 18rpx 44rpx rgba(86, 63, 140, 0.22)'
  }
}

export const defaultSkin = 'coral'

// 中性色 / 语义色（不随皮肤变化）
export const palette = {
  ink: '#24201B',
  ink2: '#4B453D',
  muted: '#8C847A',
  faint: '#B7AFA4',
  line: '#EEE8E0',
  lineStrong: '#E2D9CE',
  bg: '#F7F3ED',
  surface: '#FFFFFF',
  surfaceAlt: '#FBF7F1',
  gold: '#DFA54C',
  success: '#2F9E6B',
  warning: '#D99A2B',
  danger: '#D6453D',
  info: '#3B7C89',
  overlay: 'rgba(28, 23, 18, 0.48)'
}

// 字号（rpx）
export const fontSize = {
  display: 64,
  h1: 44,
  h2: 36,
  h3: 32,
  body: 28,
  sm: 24,
  xs: 22,
  micro: 20
}

// 圆角（rpx）
export const radius = {
  xs: 8,
  sm: 12,
  md: 20,
  lg: 28,
  xl: 36,
  pill: 999
}

// 间距（rpx）
export const spacing = {
  xxs: 8,
  xs: 12,
  sm: 16,
  md: 24,
  lg: 32,
  xl: 40,
  xxl: 56
}

export const shadow = {
  card: '0 12rpx 36rpx rgba(72, 52, 34, 0.06)',
  cardHover: '0 16rpx 44rpx rgba(72, 52, 34, 0.1)',
  navbar: '0 8rpx 24rpx rgba(72, 52, 34, 0.05)'
}

/**
 * 生成运行时可注入的 CSS 变量字符串。
 * 页面根节点绑定 :style="themeVars" 即可让整页跟随皮肤，
 * App / H5 / 小程序 三端一致。
 */
export function buildThemeVars(skinKey = defaultSkin) {
  const s = skins[skinKey] || skins[defaultSkin]
  return [
    `--brand-primary:${s.primary}`,
    `--brand-deep:${s.deep}`,
    `--brand-soft:${s.soft}`,
    `--brand-tint:${s.tint}`,
    `--brand-gradient:${s.gradient}`,
    `--brand-shadow:${s.shadow}`
  ].join(';')
}
