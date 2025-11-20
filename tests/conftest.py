import pytest
from rest_framework.test import APIClient

from accounts.models import User
from accounts.services.balance_service import BalanceService
from markets.models import Stock


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def user(db):
    user = User.objects.create_user(email="user@example.com", password="SuperSecret1!")
    BalanceService().deposit(user, 10000)
    return user


@pytest.fixture
def auth_client(api_client, user):
    response = api_client.post(
        "/api/v1/auth/login/",
        {"email": "user@example.com", "password": "SuperSecret1!"},
        format="json",
    )
    token = response.data["data"]["access"]
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
    return api_client


@pytest.fixture
def stock(db):
    return Stock.objects.create(
        ticker="ACME",
        name="Acme Corp",
        exchange="NYSE",
        sector="Industrials",
        last_price=100,
    )
