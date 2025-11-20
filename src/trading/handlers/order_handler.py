from rest_framework import status
from rest_framework.request import Request

from accounts.services.balance_service import BalanceService
from core.exceptions import InsufficientBalance
from core.responses import Response
from trading.serializers.order import TradeOrderCreateSerializer, TradeOrderSerializer
from trading.services.order_service import TradeOrderService
from worker.tasks.trading import process_trade_order


class TradeOrderHandler:
    def __init__(self):
        self.order_service = TradeOrderService()
        self.balance_service = BalanceService()

    def create(self, request: Request) -> Response:
        serializer = TradeOrderCreateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                success=False,
                status_code=status.HTTP_400_BAD_REQUEST,
                errors=serializer.errors,
            )
        order = self.order_service.create_order(user=request.user, **serializer.validated_data)
        try:
            if order.side == order.Side.BUY:
                self.balance_service.lock_funds(request.user, order.total_value())
        except InsufficientBalance as exc:
            self.order_service.update_status(order, order.Status.REJECTED, detail=str(exc))
            return Response(
                success=False,
                status_code=status.HTTP_400_BAD_REQUEST,
                errors={"balance": [str(exc)]},
            )
        process_trade_order.delay(str(order.id))
        data = TradeOrderSerializer(order).data
        return Response(
            data=data,
            message="Order submitted for processing",
            status_code=status.HTTP_202_ACCEPTED,
        )

    def list(self, request: Request) -> Response:
        queryset = self.order_service.list_orders(user=request.user, filters=request.query_params)
        serializer = TradeOrderSerializer(queryset, many=True)
        return Response(data=serializer.data)
