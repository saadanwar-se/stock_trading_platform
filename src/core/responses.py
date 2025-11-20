from rest_framework import status
from rest_framework.response import Response as DRFResponse


class Response(DRFResponse):
    def __init__(
        self,
        data=None,
        status_code=status.HTTP_200_OK,
        message=None,
        success=True,
        pagination=None,
        errors=None,
    ):
        payload = {
            "success": success,
            "status_code": status_code,
            "message": message,
            "data": data,
            "errors": errors,
        }
        if pagination:
            payload.update(pagination)
        super().__init__(data=payload, status=status_code)
