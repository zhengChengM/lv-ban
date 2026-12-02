import { reactive } from 'vue'
import { get, post } from '@/utils/request'

export const walletStore = reactive({
  balance: 0,
  frozen: 0,
  totalIncome: 0,
  withdrawMin: 50,
  records: []
})

export async function loadWallet() {
  const data = await get('/api/wallet')
  walletStore.balance = data.balance || 0
  walletStore.frozen = data.frozen || 0
  walletStore.totalIncome = data.totalIncome || 0
  walletStore.withdrawMin = data.withdrawMin || 50
  walletStore.records = data.records || []
  return data
}

export async function withdraw(amount, account = '支付宝', accountNo = '') {
  const value = Number(amount)
  if (!value || Number.isNaN(value)) {
    return { ok: false, msg: '请输入提现金额' }
  }
  try {
    await post('/api/wallet/withdrawals', { amount: value, account, accountNo })
    return { ok: true }
  } catch (err) {
    return { ok: false, msg: err.message }
  }
}
