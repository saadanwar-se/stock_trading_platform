from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from trading.handlers.order_handler import TradeOrderHandler
from trading.serializers.order import TradeOrderCreateSerializer, TradeOrderSerializer


class TradeOrderSubmitView(APIView):
    permission_classes = [IsAuthenticated]
    handler_class = TradeOrderHandler

    @extend_schema(
        summary="Submit trade order",
        request=TradeOrderCreateSerializer,
        responses={
            202: OpenApiResponse(response=TradeOrderSerializer),
            400: OpenApiResponse(description="Validation error"),
        },
    )
    def post(self, request):
        return self.handler_class().create(request)


class TradeOrderListView(APIView):
    permission_classes = [IsAuthenticated]
    handler_class = TradeOrderHandler

    @extend_schema(
        summary="List trade orders",
        responses={200: OpenApiResponse(response=TradeOrderSerializer(many=True))},
    )
    def get(self, request):
        return self.handler_class().list(request)
