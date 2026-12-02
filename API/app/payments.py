"""支付网关抽象。

当前使用 MockGateway 跑通业务流程；接入微信支付 / 支付宝时，
新增一个 PaymentGateway 子类并在 `get_gateway()` 中返回即可，
订单与退款逻辑无需改动。
"""
import random
from dataclasses import dataclass

from app.utils import now_text


@dataclass
class GatewayResult:
    success: bool
    trade_no: str = ""
    message: str = ""


class PaymentGateway:
    """支付渠道接口。"""

    def charge(self, order_id: str, amount: float, channel: str) -> GatewayResult:
        raise NotImplementedError

    def refund(self, order_id: str, amount: float, reason: str) -> GatewayResult:
        raise NotImplementedError


class MockGateway(PaymentGateway):
    """演示网关：不做任何网络调用，直接返回成功并生成交易号。"""

    def charge(self, order_id: str, amount: float, channel: str) -> GatewayResult:
        if amount <= 0:
            return GatewayResult(False, message="支付金额不合法")
        suffix = now_text()[:10].replace("-", "")
        return GatewayResult(True, trade_no=f"MOCKPAY{suffix}{random.randint(100000, 999999)}")

    def refund(self, order_id: str, amount: float, reason: str) -> GatewayResult:
        if amount <= 0:
            return GatewayResult(False, message="退款金额不合法")
        suffix = now_text()[:10].replace("-", "")
        return GatewayResult(True, trade_no=f"MOCKREF{suffix}{random.randint(100000, 999999)}")


_gateway: PaymentGateway = MockGateway()


def get_gateway() -> PaymentGateway:
    return _gateway
