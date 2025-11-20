from django.urls import include, path

urlpatterns = [
    path("auth/", include("api.v1.accounts.urls")),
    path("stocks/", include("api.v1.markets.urls")),
    path("trading/", include("api.v1.trading.urls")),
]
