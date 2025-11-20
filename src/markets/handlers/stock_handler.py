from rest_framework import status
from rest_framework.request import Request

from core.pagination import StandardPageNumberPagination
from core.responses import Response
from markets.serializers.stock import StockIngestionSerializer, StockSerializer
from markets.services.stock_service import StockService


class StockHandler:
    def __init__(self):
        self.service = StockService()

    def ingest(self, request: Request) -> Response:
        payload = request.data
        many = isinstance(payload, list)
        serializer = StockIngestionSerializer(data=payload, many=many)
        if not serializer.is_valid():
            return Response(
                success=False,
                status_code=status.HTTP_400_BAD_REQUEST,
                errors=serializer.errors,
            )
        payloads = serializer.validated_data
        ingested = self.service.ingest(payloads if many else [payloads])
        serialized = StockSerializer(ingested, many=True).data
        data = serialized if many else serialized[0]
        return Response(
            data=data,
            message="Stocks ingested successfully",
            status_code=status.HTTP_201_CREATED,
        )

    def list(self, request: Request) -> Response:
        filters = self._normalize_filters(request)
        queryset = self.service.list(filters)

        paginator = StandardPageNumberPagination()
        page = paginator.paginate_queryset(queryset, request)
        serializer = StockSerializer(page if page is not None else queryset, many=True)

        pagination = None
        if page is not None:
            pagination = {
                "count": paginator.page.paginator.count,
                "page": paginator.page.number,
                "page_size": paginator.get_page_size(request),
                "next": paginator.get_next_link(),
                "previous": paginator.get_previous_link(),
            }
        return Response(data=serializer.data, pagination=pagination)

    def _normalize_filters(self, request: Request) -> dict:
        return {key: request.query_params.get(key) for key in request.query_params}
