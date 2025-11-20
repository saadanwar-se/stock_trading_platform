from decimal import Decimal

from django.db import transaction

from trading.models import PortfolioPosition, TradeOrder


class PortfolioService:
    def apply_trade(self, order: TradeOrder) -> PortfolioPosition:
        with transaction.atomic():
            position, _ = PortfolioPosition.objects.select_for_update().get_or_create(
                user=order.user,
                stock=order.stock,
            )
            position.adjust(order.side, order.quantity, order.limit_price)
            if order.side == TradeOrder.Side.SELL and position.quantity == 0:
                position.average_price = Decimal("0")
                position.save(update_fields=["average_price", "updated_at"])
            return position
