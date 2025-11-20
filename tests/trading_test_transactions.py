import pytest

from trading.models import TradeOrder


@pytest.mark.django_db
def test_buy_order_flow(auth_client, user, stock):
    payload = {
        "stock": str(stock.id),
        "side": "BUY",
        "quantity": 10,
        "limit_price": "50.00",
    }
    response = auth_client.post("/api/v1/trading/orders/submit/", payload, format="json")
    assert response.status_code == 202
    order_id = response.data["data"]["id"]
    order = TradeOrder.objects.get(id=order_id)
    assert order.status in {TradeOrder.Status.VALIDATING, TradeOrder.Status.EXECUTED}
