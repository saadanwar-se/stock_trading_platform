from __future__ import annotations

from django.db import transaction
from django.utils import timezone

from trading.models import TradeOrder, TransactionEvent


class TradeOrderService:
    def create_order(self, *, user, stock, side, quantity, limit_price) -> TradeOrder:
        with transaction.atomic():
            order = TradeOrder.objects.create(
                user=user,
                stock=stock,
                side=side,
                quantity=quantity,
                limit_price=limit_price,
            )
            TransactionEvent.objects.create(order=order, status=order.status)
        return order

    def update_status(self, order: TradeOrder, status: str, detail: str = "") -> TradeOrder:
        order.status = status
        order.failure_reason = detail if status == TradeOrder.Status.REJECTED else ""
        if status == TradeOrder.Status.EXECUTED:
            order.executed_at = timezone.now()
            order.executed_price = order.limit_price
        order.save(
            update_fields=[
                "status",
                "failure_reason",
                "executed_at",
                "executed_price",
                "updated_at",
            ]
        )
        TransactionEvent.objects.create(order=order, status=status, detail=detail or "")
        return order

    def list_orders(self, *, user, filters):
        qs = TradeOrder.objects.filter(user=user)
        if status := filters.get("status"):
            qs = qs.filter(status=status)
        if stock := filters.get("stock"):
            qs = qs.filter(stock_id=stock)
        if side := filters.get("side"):
            qs = qs.filter(side=side)
        return qs.order_by("-created_at")
