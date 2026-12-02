/**
 * 旅伴 · 运营中台状态枚举（纯 UI 元数据）
 */

export const ORDER_STATUS = {
  0: { label: '待支付', tone: 'amber', color: '#d99a2b', desc: '等待游客完成支付' },
  1: { label: '待服务', tone: 'blue', color: '#3b7c89', desc: '地陪已确认，等待行程开始' },
  2: { label: '服务中', tone: 'green', color: '#2f9e6b', desc: '行程进行中' },
  3: { label: '待评价', tone: 'coral', color: '#e8603c', desc: '服务已结束，等待游客评价' },
  4: { label: '已完成', tone: 'gray', color: '#8c847a', desc: '订单已完成' },
  5: { label: '已取消', tone: 'gray', color: '#b7afa4', desc: '订单已关闭' }
}

export const GUIDE_STATUS = {
  active: { label: '服务中', tone: 'green' },
  paused: { label: '已暂停', tone: 'amber' },
  banned: { label: '已封禁', tone: 'red' }
}

export const AUDIT_STATUS = {
  pending: { label: '待审核', tone: 'amber' },
  approved: { label: '已通过', tone: 'green' },
  rejected: { label: '已驳回', tone: 'red' }
}

export const GOODS_STATUS = {
  online: { label: '已上线', tone: 'green' },
  offline: { label: '已下架', tone: 'gray' },
  pending: { label: '待审核', tone: 'amber' },
  forced: { label: '强制下线', tone: 'red' }
}

export const POST_STATUS = {
  published: { label: '已发布', tone: 'green' },
  pending: { label: '待审核', tone: 'amber' },
  hidden: { label: '已隐藏', tone: 'gray' },
  rejected: { label: '已驳回', tone: 'red' }
}

export const WITHDRAW_STATUS = {
  pending: { label: '待处理', tone: 'amber' },
  approved: { label: '已打款', tone: 'green' },
  rejected: { label: '已驳回', tone: 'red' }
}

export const GOODS_TYPES = ['城市漫步', '周边包车', '美食探店', '摄影跟拍', '人文讲解', '户外徒步']
