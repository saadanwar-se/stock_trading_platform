from __future__ import annotations

from django.db import models

from core.mixins import TimestampedModel, UUIDPrimaryKeyModel


class Stock(UUIDPrimaryKeyModel, TimestampedModel):
    ticker = models.CharField(max_length=8, unique=True)
    name = models.CharField(max_length=255)
    exchange = models.CharField(max_length=32, default="NYSE")
    sector = models.CharField(max_length=64, blank=True)
    last_price = models.DecimalField(max_digits=12, decimal_places=2)
    metadata = models.JSONField(default=dict, blank=True)
    ingested_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["ticker"]

    def __str__(self):
        return f"{self.ticker} - {self.name}"
