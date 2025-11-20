import pytest


@pytest.mark.django_db
def test_stock_listing_with_filters(auth_client, stock):
    response = auth_client.get("/api/v1/stocks/", {"ticker": "ACME"})
    assert response.status_code == 200
    assert len(response.data["data"]) == 1
    assert response.data["data"][0]["ticker"] == "ACME"
