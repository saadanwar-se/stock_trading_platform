from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.views import APIView

from accounts.handlers.auth_handler import AuthHandler
from accounts.handlers.profile_handler import ProfileHandler
from accounts.serializers.registration import (
    AuthTokenSerializer,
    ProfileSerializer,
    RefreshTokenSerializer,
    RegistrationSerializer,
    BalanceSerializer,
)


class RegisterView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []
    handler_class = AuthHandler

    @extend_schema(
        summary="Register user",
        request=RegistrationSerializer,
        responses={
            201: OpenApiResponse(response=ProfileSerializer, description="User registered"),
            400: OpenApiResponse(description="Validation error"),
        },
    )
    def post(self, request):
        return self.handler_class().register(request)


class LoginView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []
    handler_class = AuthHandler

    @extend_schema(
        summary="Obtain JWT tokens",
        request=AuthTokenSerializer,
        responses={
            200: OpenApiResponse(response=AuthTokenSerializer, description="Tokens issued"),
            400: OpenApiResponse(description="Invalid credentials"),
        },
    )
    def post(self, request):
        return self.handler_class().login(request)


class RefreshTokenView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []
    handler_class = AuthHandler

    @extend_schema(
        summary="Refresh JWT tokens",
        request=RefreshTokenSerializer,
        responses={
            200: OpenApiResponse(response=RefreshTokenSerializer, description="Tokens refreshed"),
            401: OpenApiResponse(description="Invalid refresh token"),
        },
    )
    def post(self, request):
        return self.handler_class().refresh(request)


class MeView(APIView):
    permission_classes = [IsAuthenticated]
    handler_class = ProfileHandler

    @extend_schema(
        summary="Fetch authenticated user profile",
        responses={200: OpenApiResponse(response=ProfileSerializer)},
    )
    def get(self, request):
        return self.handler_class().me(request)


class BalanceView(APIView):
    permission_classes = [IsAuthenticated]
    handler_class = ProfileHandler

    @extend_schema(
        summary="Fetch account balance",
        responses={200: OpenApiResponse(response=BalanceSerializer)},
    )
    def get(self, request):
        return self.handler_class().balance(request)
