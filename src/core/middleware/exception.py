from django.http import JsonResponse
from rest_framework import status


def build_error_payload(detail: str):
    return {
        "success": False,
        "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
        "message": "An unexpected error occurred.",
        "errors": [{"detail": detail}],
        "data": None,
    }


class ExceptionMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        try:
            return self.get_response(request)
        except Exception as exc:  # pragma: no cover
            if request.path.startswith("/api/"):
                return JsonResponse(
                    build_error_payload(str(exc)),
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR,
                )
            raise
