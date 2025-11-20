from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from markets.handlers.stock_handler import StockHandler
from markets.serializers.stock import StockIngestionSerializer, StockSerializer


class StockListView(APIView):
    permission_classes = [IsAuthenticated]
    handler_class = StockHandler

    @extend_schema(
        summary="List stocks",
        responses={200: OpenApiResponse(response=StockSerializer(many=True))},
        parameters=[],
    )
    def get(self, request):
        return self.handler_class().list(request)


class StockIngestionView(APIView):
    permission_classes = [IsAuthenticated]
    handler_class = StockHandler

    @extend_schema(
        summary="Ingest or update stocks",
        request=StockIngestionSerializer(many=True),
        responses={201: OpenApiResponse(response=StockSerializer(many=True))},
    )
    def post(self, request):
        return self.handler_class().ingest(request)
