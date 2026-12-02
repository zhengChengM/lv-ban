import { reactive } from 'vue'
import { get, post } from '@/utils/request'

export const communityStore = reactive({
  posts: []
})

function normalize(post) {
  return { ...post, comments: post.comments || [], liked: !!post.liked }
}

function upsert(post) {
  const index = communityStore.posts.findIndex((row) => row.id === post.id)
  if (index > -1) communityStore.posts[index] = normalize(post)
  else communityStore.posts.push(normalize(post))
}

export function findPost(id) {
  return communityStore.posts.find((item) => item.id === id) || null
}

export async function loadPosts({ city, mine } = {}) {
  const data = await get('/api/posts', { city, mine, page: 1, pageSize: 50 })
  communityStore.posts = (data.list || []).map(normalize)
  return communityStore.posts
}

export async function loadPost(id) {
  const data = await get(`/api/posts/${id}`)
  upsert(data)
  return data
}

export async function toggleLike(id) {
  const data = await post(`/api/posts/${id}/like`)
  const post = findPost(id)
  if (post) {
    post.liked = data.liked
    post.likes = data.likes
  }
  return data
}

export async function addPost({ content, images, location, goodsId, city }) {
  const data = await post('/api/posts', {
    content,
    images: images || [],
    location: location || '',
    goodsId: goodsId || '',
    city: city || ''
  })
  communityStore.posts.unshift(normalize(data))
  return data
}

export async function addComment(postId, content, replyTarget) {
  const data = await post(`/api/posts/${postId}/comments`, {
    content,
    parentId: replyTarget ? replyTarget.commentId : null,
    replyTo: replyTarget ? replyTarget.user : ''
  })
  upsert(data)
  return data
}
