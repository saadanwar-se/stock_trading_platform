import pytest


@pytest.mark.django_db
def test_user_registration(api_client):
    payload = {
        "email": "alice@example.com",
        "password": "SuperSecret1!",
        "confirm_password": "SuperSecret1!",
        "first_name": "Alice",
        "last_name": "Trader",
        "initial_deposit": "5000.00",
    }
    response = api_client.post("/api/v1/auth/register/", payload, format="json")
    assert response.status_code == 201
    data = response.data["data"]
    assert data["email"] == "alice@example.com"
