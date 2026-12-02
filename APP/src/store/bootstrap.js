import { loadCatalog } from '@/store/catalog'
import { loadGoods } from '@/store/goods'
import { loadPosts } from '@/store/community'
import { syncUserData } from '@/store/app'

/** 启动引导：先拉公共数据，已登录再补拉个人数据；彻底失败时抛出供调用方提示 */
export async function bootstrap() {
  const [catalog, goods, posts] = await Promise.allSettled([loadCatalog(), loadGoods(), loadPosts()])
  const allFailed = [catalog, goods, posts].every((item) => item.status === 'rejected')
  if (allFailed) throw catalog.reason
  await syncUserData()
}
