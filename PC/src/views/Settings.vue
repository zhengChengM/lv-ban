<template>
  <div class="page-enter">
    <PageHeader eyebrow="Settings" title="系统设置" desc="配置平台基础信息、交易规则与运营通知">
      <UiButton variant="secondary" @click="resetForm">重置</UiButton>
      <UiButton variant="primary" @click="save">
        <template #icon><UiIcon name="check" :size="14" /></template>
        保存设置
      </UiButton>
    </PageHeader>

    <div class="settings">
      <div class="settings__main">
        <section class="card block">
          <div class="block__head">
            <div>
              <h2 class="section-title">平台信息</h2>
              <p class="section-sub">展示在 APP 端与订单凭证中的基础信息</p>
            </div>
            <span class="block__icon"><UiIcon name="compass" :size="17" /></span>
          </div>
          <div class="form-grid">
            <label class="field">
              <span class="label">平台名称</span>
              <input v-model="form.platformName" class="input" />
            </label>
            <label class="field">
              <span class="label">品牌标语</span>
              <input v-model="form.slogan" class="input" />
            </label>
            <label class="field">
              <span class="label">客服电话</span>
              <input v-model="form.servicePhone" class="input" />
            </label>
            <label class="field">
              <span class="label">服务邮箱</span>
              <input v-model="form.serviceEmail" class="input" />
            </label>
          </div>
        </section>

        <section class="card block">
          <div class="block__head">
            <div>
              <h2 class="section-title">交易与结算</h2>
              <p class="section-sub">调整分佣比例与提现规则，修改后对新订单生效</p>
            </div>
            <span class="block__icon"><UiIcon name="wallet" :size="17" /></span>
          </div>
          <div class="form-grid">
            <label class="field">
              <span class="label">平台服务费率</span>
              <div class="input-suffix">
                <input v-model.number="form.commissionRate" class="input" type="number" min="0" max="50" />
                <span>%</span>
              </div>
            </label>
            <label class="field">
              <span class="label">单笔最低提现</span>
              <div class="input-suffix">
                <span>¥</span>
                <input v-model.number="form.withdrawMin" class="input" type="number" min="0" />
              </div>
            </label>
            <label class="field">
              <span class="label">结算周期</span>
              <select v-model="form.withdrawCycle" class="select">
                <option value="T+1">T+1（次日到账）</option>
                <option value="T+3">T+3</option>
                <option value="T+7">T+7</option>
              </select>
            </label>
            <label class="field">
              <span class="label">待支付自动取消</span>
              <div class="input-suffix">
                <input v-model.number="form.autoCancelMinutes" class="input" type="number" min="5" />
                <span>分钟</span>
              </div>
            </label>
            <label class="field">
              <span class="label">审核时效要求</span>
              <div class="input-suffix">
                <input v-model.number="form.reviewSlaHours" class="input" type="number" min="1" />
                <span>小时</span>
              </div>
            </label>
          </div>
          <div class="tip">
            <UiIcon name="info" :size="14" color="#a9856f" />
            <span>平台当前按订单金额的 {{ form.commissionRate }}% 收取服务费，地陪结算比例为 {{ 100 - form.commissionRate }}%。</span>
          </div>
        </section>

        <section class="card block">
          <div class="block__head">
            <div>
              <h2 class="section-title">通知设置</h2>
              <p class="section-sub">选择需要通过站内信与短信触达的运营事件</p>
            </div>
            <span class="block__icon"><UiIcon name="bell" :size="17" /></span>
          </div>
          <ul class="switch-list">
            <li v-for="item in notifyItems" :key="item.key" class="switch-item">
              <div>
                <p class="switch-item__title">{{ item.title }}</p>
                <p class="switch-item__desc">{{ item.desc }}</p>
              </div>
              <UiSwitch v-model="form[item.key]" />
            </li>
          </ul>
        </section>
      </div>

      <aside class="settings__side">
        <section class="card side-card">
          <div class="side-admin">
            <UiAvatar :src="session.admin.avatar" :name="session.admin.name" :size="44" />
            <div>
              <p class="side-admin__name">{{ session.admin.name }}</p>
              <p class="side-admin__role">{{ session.admin.role }}</p>
            </div>
            <UiTag tone="coral" size="sm">管理员</UiTag>
          </div>
          <div class="side-meta">
            <div><span>账号</span><b class="num">{{ maskPhone(session.admin.phone) }}</b></div>
            <div><span>权限</span><b>超级管理员</b></div>
            <div><span>版本</span><b>v1.0.0</b></div>
          </div>
        </section>

        <section class="card side-card">
          <h3 class="side-card__title">最近操作</h3>
          <ul v-if="db.auditLogs.length" class="logs">
            <li v-for="logItem in db.auditLogs.slice(0, 6)" :key="logItem.id" class="log">
              <span class="log__dot" />
              <div>
                <p class="log__title">{{ logItem.action }} · {{ logItem.target }}</p>
                <p class="log__time">{{ logItem.time }} · {{ logItem.operator }}</p>
              </div>
            </li>
          </ul>
          <p v-else class="logs-empty">本次会话暂无操作记录，审核、下架等操作会记录在这里。</p>
        </section>

        <section class="side-card side-note">
          <UiIcon name="sparkle" :size="16" color="#c64a2a" />
          <p>设置修改会记录在操作日志中，核心交易规则建议在业务低峰期调整。</p>
        </section>
      </aside>
    </div>
  </div>
</template>

<script setup>
import { reactive } from 'vue'
import PageHeader from '@/components/ui/PageHeader.vue'
import UiButton from '@/components/ui/UiButton.vue'
import UiIcon from '@/components/ui/UiIcon.vue'
import UiAvatar from '@/components/ui/UiAvatar.vue'
import UiTag from '@/components/ui/UiTag.vue'
import UiSwitch from '@/components/ui/UiSwitch.vue'
import { db, saveSettings } from '@/store/admin'
import { session } from '@/store/session'
import { maskPhone } from '@/utils/format'
import { toast } from '@/store/ui'

const form = reactive({ ...db.settings })

const notifyItems = [
  { key: 'notifyAudit', title: '入驻审核提醒', desc: '有新的地陪入驻申请时通知' },
  { key: 'notifyWithdraw', title: '提现待处理提醒', desc: '提现申请超过 12 小时未处理时通知' },
  { key: 'notifyReport', title: '社区举报提醒', desc: '内容被举报时即时通知运营' },
  { key: 'notifyWeekly', title: '经营周报', desc: '每周一推送上周经营数据摘要' }
]

function save() {
  if (form.commissionRate < 0 || form.commissionRate > 50) {
    toast('服务费率需在 0 - 50% 之间', 'error')
    return
  }
  saveSettings({ ...form })
  toast('设置已保存')
}

function resetForm() {
  Object.assign(form, db.settings)
  toast('已恢复为当前生效配置', 'info')
}
</script>

<style scoped>
.settings {
  display: grid;
  grid-template-columns: minmax(0, 2fr) minmax(280px, 1fr);
  gap: 16px;
  align-items: start;
  max-width: 1400px;
}

.settings__main {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.settings__side {
  display: flex;
  flex-direction: column;
  gap: 16px;
  position: sticky;
  top: 0;
}

.block {
  padding: 20px 22px 22px;
}

.block__head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 18px;
}

.block__icon {
  width: 34px;
  height: 34px;
  border-radius: 10px;
  background: var(--brand-soft);
  color: var(--brand-deep);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.form-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 14px 16px;
}

.input-suffix {
  position: relative;
  display: flex;
  align-items: center;
  gap: 0;
}

.input-suffix .input {
  padding-right: 38px;
}

.input-suffix span {
  position: absolute;
  right: 12px;
  font-size: 11.5px;
  color: var(--faint);
  pointer-events: none;
}

.input-suffix span:first-child {
  left: 12px;
  right: auto;
}

.input-suffix span:first-child + .input {
  padding-left: 24px;
}

.input-suffix:has(span:first-child) .input {
  padding-left: 24px;
}

.tip {
  display: flex;
  align-items: center;
  gap: 7px;
  margin-top: 16px;
  padding: 10px 12px;
  border-radius: 9px;
  background: #fdf7f1;
  border: 1px solid #f5e7d9;
  font-size: 11px;
  color: #a9856f;
}

.switch-list {
  display: flex;
  flex-direction: column;
}

.switch-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 13px 0;
  border-bottom: 1px solid var(--line-soft);
}

.switch-item:last-child {
  border-bottom: none;
  padding-bottom: 0;
}

.switch-item__title {
  font-size: 12.5px;
  font-weight: 500;
}

.switch-item__desc {
  font-size: 11px;
  color: var(--faint);
  margin-top: 1px;
}

/* 侧栏 */
.side-card {
  padding: 16px;
}

.side-admin {
  display: flex;
  align-items: center;
  gap: 10px;
  padding-bottom: 14px;
  border-bottom: 1px solid var(--line-soft);
}

.side-admin__name {
  font-size: 13px;
  font-weight: 600;
}

.side-admin__role {
  font-size: 10.5px;
  color: var(--faint);
}

.side-admin :deep(.ui-tag) {
  margin-left: auto;
}

.side-meta {
  padding-top: 10px;
  display: flex;
  flex-direction: column;
  gap: 7px;
}

.side-meta > div {
  display: flex;
  justify-content: space-between;
  font-size: 11.5px;
  color: var(--muted);
}

.side-meta b {
  color: var(--ink-2);
  font-weight: 500;
}

.side-card__title {
  font-size: 12.5px;
  font-weight: 600;
  margin-bottom: 12px;
}

.logs {
  display: flex;
  flex-direction: column;
  gap: 11px;
}

.log {
  display: flex;
  gap: 8px;
  align-items: flex-start;
}

.log__dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--brand-tint);
  margin-top: 6px;
  flex-shrink: 0;
}

.log__title {
  font-size: 11.5px;
  color: var(--ink-2);
  line-height: 1.5;
}

.log__time {
  font-size: 10px;
  color: var(--faint);
  margin-top: 1px;
}

.logs-empty {
  font-size: 11px;
  color: var(--faint);
  line-height: 1.7;
}

.side-note {
  display: flex;
  gap: 8px;
  background: linear-gradient(150deg, #fdf1e8 0%, #fbe6da 100%);
  border: 1px solid #f7ddcd;
  border-radius: 14px;
}

.side-note p {
  font-size: 10.5px;
  color: #a9856f;
  line-height: 1.7;
}

@media (max-width: 1100px) {
  .settings {
    grid-template-columns: minmax(0, 1fr);
  }

  .settings__side {
    position: static;
  }
}

@media (max-width: 720px) {
  .form-grid {
    grid-template-columns: minmax(0, 1fr);
  }
}
</style>
