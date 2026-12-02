<template>
  <div class="page-enter">
    <PageHeader eyebrow="Team" title="管理员账号" desc="管理运营中台的账号与角色权限，仅超级管理员可操作">
      <UiButton variant="primary" @click="openCreate">
        <template #icon><UiIcon name="users" :size="14" /></template>
        新增账号
      </UiButton>
    </PageHeader>

    <section class="stat-grid">
      <article v-for="item in summary" :key="item.label" class="card stat">
        <div class="stat__top">
          <span class="stat__label">{{ item.label }}</span>
          <span class="stat__icon" :style="{ background: item.bg, color: item.color }">
            <UiIcon :name="item.icon" :size="15" />
          </span>
        </div>
        <p class="stat__value num">{{ item.value }}</p>
        <p class="stat__hint">{{ item.hint }}</p>
      </article>
    </section>

    <section class="card list-card">
      <div class="toolbar">
        <div class="search-input toolbar__search">
          <span class="search-icon"><UiIcon name="search" :size="14" /></span>
          <input v-model="keyword" class="input" placeholder="搜索姓名 / 手机号" />
        </div>
        <span class="toolbar__count">共 <b class="num">{{ filtered.length }}</b> 个账号</span>
      </div>

      <UiTable
        :columns="columns"
        :rows="filtered"
        empty-icon="users"
        empty-title="暂无子账号"
        empty-desc="点击右上角新增运营或财务账号"
      >
        <template #cell-name="{ row }">
          <div class="person">
            <UiAvatar :src="row.avatar" :name="row.name" :size="28" />
            <span>{{ row.name }}</span>
          </div>
        </template>
        <template #cell-phone="{ row }">
          <span class="num">{{ row.phone }}</span>
        </template>
        <template #cell-roleKey="{ row }">
          <select
            class="select select--inline"
            :value="row.roleKey"
            :disabled="row.id === currentAdminId"
            @change="onRoleChange(row, $event)"
          >
            <option value="super">超级管理员</option>
            <option value="finance">财务</option>
            <option value="operator">运营</option>
          </select>
        </template>
        <template #cell-status="{ row }">
          <UiTag :tone="row.status === 'normal' ? 'success' : 'danger'" dot>
            {{ row.status === 'normal' ? '正常' : '已禁用' }}
          </UiTag>
        </template>
        <template #cell-createdAt="{ row }">
          <span class="num muted">{{ row.createdAt || '—' }}</span>
        </template>
        <template #cell-actions="{ row }">
          <UiButton
            v-if="row.id !== currentAdminId"
            :variant="row.status === 'normal' ? 'danger' : 'secondary'"
            size="sm"
            @click="onToggle(row)"
          >
            {{ row.status === 'normal' ? '禁用' : '启用' }}
          </UiButton>
          <span v-else class="self-tag">当前登录</span>
        </template>
      </UiTable>
    </section>

    <UiModal v-model="createOpen" title="新增管理员" subtitle="新账号可直接用手机号 + 验证码登录" :width="440">
      <div class="form">
        <label class="form__item">
          <span class="form__label">手机号</span>
          <input v-model="form.phone" class="input" placeholder="用于登录的手机号" />
        </label>
        <label class="form__item">
          <span class="form__label">姓名</span>
          <input v-model="form.name" class="input" placeholder="留空则自动生成" />
        </label>
        <label class="form__item">
          <span class="form__label">角色</span>
          <select v-model="form.roleKey" class="select">
            <option value="operator">运营</option>
            <option value="finance">财务</option>
            <option value="super">超级管理员</option>
          </select>
        </label>
        <p v-if="formError" class="form__error">{{ formError }}</p>
      </div>
      <template #footer>
        <UiButton variant="secondary" @click="createOpen = false">取消</UiButton>
        <UiButton variant="primary" @click="submitCreate">确认新增</UiButton>
      </template>
    </UiModal>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import PageHeader from '@/components/ui/PageHeader.vue'
import UiButton from '@/components/ui/UiButton.vue'
import UiIcon from '@/components/ui/UiIcon.vue'
import UiTag from '@/components/ui/UiTag.vue'
import UiAvatar from '@/components/ui/UiAvatar.vue'
import UiTable from '@/components/ui/UiTable.vue'
import UiModal from '@/components/ui/UiModal.vue'
import {
  changeAccountRole,
  createAccount,
  loadAccounts,
  toggleAccount
} from '@/store/admin'
import { session } from '@/store/session'
import { toast } from '@/store/ui'

const rows = ref([])
const keyword = ref('')
const createOpen = ref(false)
const formError = ref('')
const form = ref({ phone: '', name: '', roleKey: 'operator' })

const currentAdminId = computed(() => session.admin.id || '')

const columns = [
  { key: 'name', title: '姓名', width: 150 },
  { key: 'phone', title: '手机号', width: 150 },
  { key: 'roleKey', title: '角色', width: 160 },
  { key: 'status', title: '状态', width: 110 },
  { key: 'createdAt', title: '开通时间', width: 150 },
  { key: 'actions', title: '操作', width: 130 }
]

const filtered = computed(() => {
  const text = keyword.value.trim()
  if (!text) return rows.value
  return rows.value.filter((item) => (item.name || '').includes(text) || (item.phone || '').includes(text))
})

const summary = computed(() => [
  {
    label: '账号总数',
    value: rows.value.length,
    hint: '含超级管理员',
    icon: 'users',
    color: '#3b7c89',
    bg: '#eaf3f5'
  },
  {
    label: '超级管理员',
    value: rows.value.filter((item) => item.roleKey === 'super').length,
    hint: '拥有全部权限',
    icon: 'shield',
    color: '#e8603c',
    bg: '#fdeee8'
  },
  {
    label: '已禁用',
    value: rows.value.filter((item) => item.status !== 'normal').length,
    hint: '无法登录中台',
    icon: 'settings',
    color: '#8a6425',
    bg: '#fdf6e9'
  }
])

async function load() {
  try {
    rows.value = await loadAccounts()
  } catch (error) {
    toast(error.message || '仅超级管理员可查看账号列表', 'error')
  }
}

onMounted(load)

function openCreate() {
  form.value = { phone: '', name: '', roleKey: 'operator' }
  formError.value = ''
  createOpen.value = true
}

async function submitCreate() {
  formError.value = ''
  if (!form.value.phone.trim()) {
    formError.value = '请填写手机号'
    return
  }
  try {
    const item = await createAccount({ ...form.value })
    rows.value.push(item)
    createOpen.value = false
    toast('账号已开通')
  } catch (error) {
    formError.value = error.message || '新增失败'
  }
}

async function onRoleChange(row, event) {
  const next = event.target.value
  try {
    const updated = await changeAccountRole(row.id, next)
    Object.assign(row, updated)
    toast('角色已更新')
  } catch (error) {
    event.target.value = row.roleKey
    toast(error.message, 'error')
  }
}

async function onToggle(row) {
  try {
    const updated = await toggleAccount(row.id)
    Object.assign(row, updated)
    toast(updated.status === 'normal' ? '账号已启用' : '账号已禁用')
  } catch (error) {
    toast(error.message, 'error')
  }
}
</script>

<style lang="scss" scoped>
.select--inline {
  height: 30px;
  padding: 0 8px;
  border-radius: 8px;
  font-size: 12px;
}

.self-tag {
  font-size: 12px;
  color: #a39a8e;
}

.form {
  display: flex;
  flex-direction: column;
  gap: 14px;

  &__item {
    display: flex;
    flex-direction: column;
    gap: 6px;
  }

  &__label {
    font-size: 12px;
    color: #7c746a;
  }

  &__error {
    margin: 0;
    font-size: 12px;
    color: #d9534f;
  }
}
</style>
