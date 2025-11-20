from django.urls import path

from api.v1.trading.views import TradeOrderListView, TradeOrderSubmitView

urlpatterns = [
    path("orders/", TradeOrderListView.as_view(), name="trade-orders"),
    path("orders/submit/", TradeOrderSubmitView.as_view(), name="trade-order-submit"),
]
