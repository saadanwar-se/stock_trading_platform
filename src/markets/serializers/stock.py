from rest_framework import serializers

from markets.models import Stock


class StockSerializer(serializers.ModelSerializer):
    class Meta:
        model = Stock
        fields = (
            "id",
            "ticker",
            "name",
            "exchange",
            "sector",
            "last_price",
            "metadata",
            "ingested_at",
        )
        read_only_fields = fields


class StockIngestionSerializer(serializers.Serializer):
    ticker = serializers.CharField(max_length=8)
    name = serializers.CharField(max_length=255)
    exchange = serializers.CharField(max_length=32)
    sector = serializers.CharField(max_length=64, allow_blank=True, required=False)
    last_price = serializers.DecimalField(max_digits=12, decimal_places=2)
    metadata = serializers.DictField(required=False)

    def create(self, validated_data):
        stock, _ = Stock.objects.update_or_create(
            ticker=validated_data["ticker"],
            defaults=validated_data,
        )
        return stock
