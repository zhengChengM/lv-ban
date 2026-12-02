"""核心资金与订单逻辑测试。"""
from datetime import datetime, timedelta

from app.jobs import cancel_expired_orders
from app.models import Guide, Order, Setting, Transaction, User, Wallet, WalletRecord
from app.payments import MockGateway
from app.services import settle_order


def _base_entities(db, amount: float = 100.0, status: int = 3):
    db.add(User(id="u_t", phone="13000000000", name="测试游客"))
    db.add(Guide(id="g_t", name="测试地陪", city="成都"))
    order = Order(
        id="LB_TEST_1",
        user_id="u_t",
        goods_id="svc_t",
        guide_id="g_t",
        city="成都",
        title="测试服务",
        amount=amount,
        status=status,
        created_at="2026-11-01 10:00",
    )
    db.add(order)
    db.commit()
    return order


def test_settle_order_split(db):
    """结算按平台 15% / 地陪 85% 拆分，且写入钱包与平台流水。"""
    order = _base_entities(db, amount=100.0)
    user = db.get(User, "u_t")

    settle_order(db, order, user)
    db.commit()

    wallet = db.get(Wallet, "g_t")
    assert wallet is not None
    assert round(wallet.balance, 2) == 85.0
    assert round(wallet.total_income, 2) == 85.0

    record = db.query(WalletRecord).filter(WalletRecord.order_id == order.id).first()
    assert record is not None
    assert round(record.amount, 2) == 85.0

    tx = db.query(Transaction).filter(Transaction.order_id == order.id).first()
    assert tx is not None
    assert round(tx.amount, 2) == 15.0

    assert user.order_count == 1
    assert round(user.spent, 2) == 100.0


def test_cancel_expired_orders(db):
    """超过阈值的待支付订单会被自动取消并标记状态。"""
    db.add(Setting(id=1, auto_cancel_minutes=30))
    order = _base_entities(db, amount=50.0, status=0)
    order.created_at = (datetime.now() - timedelta(minutes=90)).strftime("%Y-%m-%d %H:%M")
    db.commit()

    count = cancel_expired_orders(db)
    assert count == 1
    db.refresh(order)
    assert order.status == 5


def test_cancel_expired_orders_keeps_fresh(db):
    """未超时的待支付订单不会被取消。"""
    db.add(Setting(id=1, auto_cancel_minutes=30))
    order = _base_entities(db, amount=50.0, status=0)
    order.created_at = datetime.now().strftime("%Y-%m-%d %H:%M")
    db.commit()

    assert cancel_expired_orders(db) == 0
    db.refresh(order)
    assert order.status == 0


def test_mock_gateway_charge_and_refund():
    """演示网关对合法金额返回成功并生成交易号。"""
    gateway = MockGateway()
    charge = gateway.charge("LB_TEST_1", 100.0, "微信支付")
    assert charge.success is True
    assert charge.trade_no.startswith("MOCKPAY")

    refund = gateway.refund("LB_TEST_1", 100.0, "行程变更")
    assert refund.success is True
    assert refund.trade_no.startswith("MOCKREF")

    assert gateway.charge("LB_TEST_2", 0, "微信支付").success is False
