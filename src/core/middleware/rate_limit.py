from django.utils.deprecation import MiddlewareMixin

from core.exceptions import RateLimitExceeded
from core.responses import Response
from core.utils.rate_limiter import RateLimiter


class RateLimitMiddleware(MiddlewareMixin):
    def __init__(self, get_response=None):
        super().__init__(get_response)
        self.limiter = RateLimiter()

    def process_view(self, request, _view_func, _view_args, _view_kwargs):
        if not request.path.startswith("/api/"):
            return None
        identifier = (
            f"user:{request.user.pk}"
            if request.user.is_authenticated
            else f"ip:{request.META.get('REMOTE_ADDR', 'anon')}"
        )
        key = f"{identifier}:{request.method}:{request.path}"
        try:
            self.limiter.check(key)
        except RateLimitExceeded as exc:
            return Response(
                success=False,
                status_code=exc.status_code,
                errors={"detail": exc.detail},
            )
        return None
