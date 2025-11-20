from decimal import Decimal

from rest_framework import serializers

from markets.models import Stock
from trading.models import TradeOrder


class TradeOrderSerializer(serializers.ModelSerializer):
    stock_symbol = serializers.CharField(source="stock.ticker", read_only=True)

    class Meta:
        model = TradeOrder
        fields = (
            "id",
            "stock",
            "stock_symbol",
            "side",
            "quantity",
            "limit_price",
            "status",
            "failure_reason",
            "executed_price",
            "executed_at",
            "created_at",
        )
        read_only_fields = (
            "status",
            "failure_reason",
            "executed_price",
            "executed_at",
            "created_at",
        )


class TradeOrderCreateSerializer(serializers.Serializer):
    stock = serializers.PrimaryKeyRelatedField(queryset=Stock.objects.all())
    side = serializers.ChoiceField(choices=TradeOrder.Side.choices)
    quantity = serializers.IntegerField(min_value=1)
    limit_price = serializers.DecimalField(max_digits=12, decimal_places=2)

    def validate(self, attrs):
        if attrs["limit_price"] <= Decimal("0"):
            raise serializers.ValidationError({"limit_price": "Price must be positive"})
        return attrs
