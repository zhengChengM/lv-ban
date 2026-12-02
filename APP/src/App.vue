<script setup>
import { onLaunch } from '@dcloudio/uni-app'
import { initTheme } from '@/store/app'
import { bootstrap } from '@/store/bootstrap'

let warned = false

onLaunch(() => {
  initTheme()
  bootstrap().catch(() => {
    if (warned) return
    warned = true
    uni.showToast({ title: '网络异常，部分内容暂不可用', icon: 'none' })
  })
})
</script>

<style lang="scss">
@import './styles/global.scss';
</style>
