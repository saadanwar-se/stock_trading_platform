from rest_framework import status
from rest_framework.request import Request

from accounts.serializers.registration import BalanceSerializer, ProfileSerializer
from accounts.services.balance_service import BalanceService
from core.responses import Response


class ProfileHandler:
    def me(self, request: Request) -> Response:
        serializer = ProfileSerializer(request.user)
        return Response(
            data=serializer.data,
            message="Profile fetched successfully",
        )

    def balance(self, request: Request) -> Response:
        balance = BalanceService().get_balance(request.user)
        serializer = BalanceSerializer(balance)
        return Response(
            data=serializer.data,
            message="Account balance fetched",
            status_code=status.HTTP_200_OK,
        )
