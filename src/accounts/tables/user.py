from __future__ import annotations

from decimal import Decimal

from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.contrib.auth.models import PermissionsMixin
from django.db import models

from core.mixins import TimestampedModel, UUIDPrimaryKeyModel


class UserManager(BaseUserManager):
    use_in_migrations = True

    def _create_user(self, email: str, password: str | None, **extra_fields):
        if not email:
            raise ValueError("Email must be provided")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        AccountBalance.objects.get_or_create(user=user)
        return user

    def create_user(self, email: str, password: str | None = None, **extra_fields):
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email: str, password: str, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        return self._create_user(email, password, **extra_fields)


class User(UUIDPrimaryKeyModel, TimestampedModel, AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True)
    first_name = models.CharField(max_length=150, blank=True)
    last_name = models.CharField(max_length=150, blank=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    EMAIL_FIELD = "email"
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS: list[str] = []

    objects = UserManager()

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return self.email

    @property
    def display_name(self) -> str:
        full_name = f"{self.first_name} {self.last_name}".strip()
        return full_name or self.email


class AccountBalance(UUIDPrimaryKeyModel, TimestampedModel):
    user = models.OneToOneField(User, related_name="account_balance", on_delete=models.CASCADE)
    currency = models.CharField(max_length=3, default="USD")
    available_amount = models.DecimalField(max_digits=20, decimal_places=2, default=Decimal("0"))
    locked_amount = models.DecimalField(max_digits=20, decimal_places=2, default=Decimal("0"))

    class Meta:
        verbose_name = "Account Balance"
        verbose_name_plural = "Account Balances"

    def credit(self, amount: Decimal):
        amount = Decimal(amount)
        self.available_amount += amount
        self.save(update_fields=["available_amount", "updated_at"])

    def lock(self, amount: Decimal):
        amount = Decimal(amount)
        if self.available_amount < amount:
            raise ValueError("Insufficient funds to lock")
        self.available_amount -= amount
        self.locked_amount += amount
        self.save(update_fields=["available_amount", "locked_amount", "updated_at"])

    def release(self, amount: Decimal, refund: bool = False):
        amount = Decimal(amount)
        self.locked_amount = max(Decimal("0"), self.locked_amount - amount)
        if refund:
            self.available_amount += amount
        self.save(update_fields=["available_amount", "locked_amount", "updated_at"])

    def settle(self, amount: Decimal, is_buy: bool):
        amount = Decimal(amount)
        if is_buy:
            self.locked_amount = max(Decimal("0"), self.locked_amount - amount)
        else:
            self.available_amount += amount
        self.save(update_fields=["available_amount", "locked_amount", "updated_at"])
