from rest_framework import status
from rest_framework.request import Request

from accounts.serializers.registration import (
    AuthTokenSerializer,
    ProfileSerializer,
    RefreshTokenSerializer,
    RegistrationSerializer,
)
from core.responses import Response


class AuthHandler:
    def register(self, request: Request) -> Response:
        serializer = RegistrationSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                success=False,
                status_code=status.HTTP_400_BAD_REQUEST,
                errors=serializer.errors,
            )
        user = serializer.save()
        data = ProfileSerializer(user).data
        return Response(
            data=data,
            message="User registered successfully",
            status_code=status.HTTP_201_CREATED,
        )

    def login(self, request: Request) -> Response:
        serializer = AuthTokenSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                success=False,
                status_code=status.HTTP_400_BAD_REQUEST,
                errors=serializer.errors,
            )
        return Response(
            data=serializer.validated_data,
            message="Token issued",
            status_code=status.HTTP_200_OK,
        )

    def refresh(self, request: Request) -> Response:
        serializer = RefreshTokenSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                success=False,
                status_code=status.HTTP_401_UNAUTHORIZED,
                errors=serializer.errors,
            )
        return Response(
            data=serializer.validated_data,
            message="Token refreshed",
            status_code=status.HTTP_200_OK,
        )
