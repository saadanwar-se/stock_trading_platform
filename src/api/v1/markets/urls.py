from django.urls import path

from api.v1.markets.views import StockIngestionView, StockListView

urlpatterns = [
    path("", StockListView.as_view(), name="stocks-list"),
    path("ingest/", StockIngestionView.as_view(), name="stocks-ingest"),
]
