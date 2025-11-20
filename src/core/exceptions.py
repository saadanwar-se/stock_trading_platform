from rest_framework import status
from rest_framework.exceptions import APIException


class InsufficientBalance(APIException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = "Insufficient balance to execute trade."
    default_code = "insufficient_balance"


class RateLimitExceeded(APIException):
    status_code = status.HTTP_429_TOO_MANY_REQUESTS
    default_detail = "Request limit exceeded. Try again later."
    default_code = "rate_limit_exceeded"


class InvalidTrade(APIException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = "The trade request is invalid."
    default_code = "invalid_trade"
