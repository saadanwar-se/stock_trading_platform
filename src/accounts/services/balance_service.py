from __future__ import annotations

from decimal import Decimal

from django.contrib.auth import get_user_model

from accounts.models import AccountBalance
from core.exceptions import InsufficientBalance

User = get_user_model()


class BalanceService:
    def get_balance(self, user: User) -> AccountBalance:
        balance, _ = AccountBalance.objects.get_or_create(user=user)
        return balance

    def deposit(self, user: User, amount: Decimal) -> AccountBalance:
        balance = self.get_balance(user)
        balance.credit(amount)
        return balance

    def lock_funds(self, user: User, amount: Decimal) -> AccountBalance:
        balance = self.get_balance(user)
        if balance.available_amount < amount:
            raise InsufficientBalance()
        balance.lock(amount)
        return balance

    def release_funds(self, user: User, amount: Decimal, refund: bool = False) -> AccountBalance:
        balance = self.get_balance(user)
        balance.release(amount, refund=refund)
        return balance
