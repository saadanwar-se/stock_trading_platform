from __future__ import annotations

from decimal import Decimal

from django.conf import settings
from django.db import models

from core.mixins import TimestampedModel, UUIDPrimaryKeyModel


class TradeOrder(UUIDPrimaryKeyModel, TimestampedModel):
    class Side(models.TextChoices):
        BUY = "BUY", "Buy"
        SELL = "SELL", "Sell"

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        VALIDATING = "VALIDATING", "Validating"
        EXECUTED = "EXECUTED", "Executed"
        REJECTED = "REJECTED", "Rejected"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name="trade_orders",
        on_delete=models.CASCADE,
    )
    stock = models.ForeignKey(
        "markets.Stock",
        related_name="trade_orders",
        on_delete=models.CASCADE,
    )
    side = models.CharField(max_length=4, choices=Side.choices)
    quantity = models.PositiveIntegerField()
    limit_price = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.PENDING)
    failure_reason = models.TextField(blank=True)
    executed_price = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    executed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def total_value(self) -> Decimal:
        return self.limit_price * self.quantity


class PortfolioPosition(UUIDPrimaryKeyModel, TimestampedModel):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name="positions",
        on_delete=models.CASCADE,
    )
    stock = models.ForeignKey(
        "markets.Stock",
        related_name="positions",
        on_delete=models.CASCADE,
    )
    quantity = models.PositiveIntegerField(default=0)
    average_price = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    class Meta:
        unique_together = ("user", "stock")

    def adjust(self, side: str, quantity: int, price: Decimal):
        if side == TradeOrder.Side.BUY:
            total_cost = (self.quantity * self.average_price) + (quantity * price)
            self.quantity += quantity
            self.average_price = total_cost / self.quantity
        else:
            self.quantity = max(0, self.quantity - quantity)
        self.save(update_fields=["quantity", "average_price", "updated_at"])


class TransactionEvent(UUIDPrimaryKeyModel, TimestampedModel):
    order = models.ForeignKey(
        TradeOrder,
        related_name="events",
        on_delete=models.CASCADE,
    )
    status = models.CharField(max_length=16, choices=TradeOrder.Status.choices)
    detail = models.TextField(blank=True)
