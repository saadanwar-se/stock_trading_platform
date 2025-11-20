import hashlib
import json
from typing import Iterable

from django.db.models import QuerySet

from core.services.cache import CacheService
from markets.models import Stock


class StockService:
    cache_prefix = "stocks"

    def __init__(self):
        self.cache = CacheService()

    def ingest(self, records: Iterable[dict]) -> list[Stock]:
        ingested = []
        for record in records:
            stock, _ = Stock.objects.update_or_create(
                ticker=record["ticker"],
                defaults=record,
            )
            ingested.append(stock)
        self.cache.invalidate(f"{self.cache_prefix}:*")
        return ingested

    def list(self, filters: dict) -> QuerySet[Stock]:
        queryset = Stock.objects.filter(is_active=True)
        if ticker := filters.get("ticker"):
            queryset = queryset.filter(ticker__iexact=ticker)
        if sector := filters.get("sector"):
            queryset = queryset.filter(sector__istartswith=sector)
        if exchange := filters.get("exchange"):
            queryset = queryset.filter(exchange__iexact=exchange)
        if search := filters.get("search"):
            queryset = queryset.filter(name__icontains=search)
        return queryset.order_by("ticker")

    def cached_list(self, filters: dict, page: int, page_size: int) -> dict:
        envelope = {**filters, "page": page, "page_size": page_size}
        cache_key = self._build_cache_key(envelope)
        return self.cache.fetch(
            cache_key,
            lambda: self._serialize_page(filters, page, page_size),
            timeout=60,
        )

    def _serialize_page(self, filters: dict, page: int, page_size: int) -> dict:
        from markets.serializers.stock import StockSerializer

        queryset = self.list(filters)
        total = queryset.count()
        start = (page - 1) * page_size
        end = start + page_size
        objects = list(queryset[start:end])
        data = StockSerializer(objects, many=True).data
        pagination = {
            "count": total,
            "page": page,
            "page_size": page_size,
            "has_next": end < total,
            "has_previous": start > 0,
        }
        return {"results": data, "pagination": pagination}

    def _build_cache_key(self, filters: dict) -> str:
        payload = json.dumps(filters, sort_keys=True)
        digest = hashlib.sha256(payload.encode()).hexdigest()
        return f"{self.cache_prefix}:{digest}"
