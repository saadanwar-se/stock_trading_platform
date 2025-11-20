from celery import shared_task

from accounts.services.balance_service import BalanceService
from trading.models import TradeOrder
from trading.services.order_service import TradeOrderService
from trading.services.portfolio_service import PortfolioService
from trading.services.validation_service import TradeValidationService


@shared_task(bind=True, max_retries=3, default_retry_delay=5)
def process_trade_order(self, order_id: str):
    order_service = TradeOrderService()
    validation_service = TradeValidationService()
    portfolio_service = PortfolioService()
    balance_service = BalanceService()

    try:
        order = TradeOrder.objects.select_related("user", "stock").get(pk=order_id)
        order_service.update_status(order, TradeOrder.Status.VALIDATING)
        validation_service.validate(order)
        portfolio_service.apply_trade(order)
        if order.side == TradeOrder.Side.BUY:
            balance_service.release_funds(order.user, order.total_value(), refund=False)
        else:
            balance_service.deposit(order.user, order.total_value())
        order_service.update_status(order, TradeOrder.Status.EXECUTED)
    except TradeOrder.DoesNotExist:
        return
    except Exception as exc:
        order_service.update_status(order, TradeOrder.Status.REJECTED, detail=str(exc))
        if order.side == TradeOrder.Side.BUY:
            balance_service.release_funds(order.user, order.total_value(), refund=True)
        raise self.retry(exc=exc)
