from decimal import Decimal

from django.contrib.auth import get_user_model
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer, TokenRefreshSerializer

from accounts.services.balance_service import BalanceService
from accounts.services.user_service import UserService

User = get_user_model()


class RegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    confirm_password = serializers.CharField(write_only=True, min_length=8)
    initial_deposit = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        required=False,
        default=Decimal("0"),
        write_only=True,
    )

    class Meta:
        model = User
        fields = (
            "email",
            "first_name",
            "last_name",
            "password",
            "confirm_password",
            "initial_deposit",
        )

    def validate(self, attrs):
        if attrs["password"] != attrs["confirm_password"]:
            raise serializers.ValidationError({"password": "Passwords do not match."})
        return attrs

    def create(self, validated_data):
        initial_deposit = validated_data.pop("initial_deposit", Decimal("0"))
        validated_data.pop("confirm_password")
        user = UserService().create_user(**validated_data)
        if initial_deposit > 0:
            BalanceService().deposit(user, initial_deposit)
        return user


class ProfileSerializer(serializers.ModelSerializer):
    balance = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ("id", "email", "first_name", "last_name", "balance", "created_at")
        read_only_fields = fields

    def get_balance(self, obj):
        balance = getattr(obj, "account_balance", None)
        if not balance:
            return {"available": "0.00", "locked": "0.00"}
        return {
            "available": str(balance.available_amount),
            "locked": str(balance.locked_amount),
            "currency": balance.currency,
        }


class BalanceSerializer(serializers.Serializer):
    available_amount = serializers.DecimalField(max_digits=20, decimal_places=2)
    locked_amount = serializers.DecimalField(max_digits=20, decimal_places=2)
    currency = serializers.CharField()


class AuthTokenSerializer(TokenObtainPairSerializer):
    username_field = User.EMAIL_FIELD


class RefreshTokenSerializer(TokenRefreshSerializer):
    pass
