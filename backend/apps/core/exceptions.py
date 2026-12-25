"""Centralized DRF exception handling for consistent JSON error responses."""

import logging

from rest_framework import status
from rest_framework.exceptions import APIException
from rest_framework.response import Response
from rest_framework.views import exception_handler

logger = logging.getLogger(__name__)


def custom_exception_handler(exc: Exception, context: dict) -> Response:
    """Return a consistent JSON error envelope for all DRF and unhandled API errors."""
    response = exception_handler(exc, context)

    if response is not None:
        code = "api_error"
        if isinstance(exc, APIException) and hasattr(exc, "default_code"):
            code = str(exc.default_code)

        message = "An error occurred while processing the request."
        details = response.data

        if isinstance(response.data, dict) and "detail" in response.data:
            message = str(response.data["detail"])
            extra = {k: v for k, v in response.data.items() if k != "detail"}
            details = extra if extra else None
        elif response.status_code == status.HTTP_400_BAD_REQUEST:
            code = "validation_error"
            message = "Request validation failed."

        response.data = {
            "success": False,
            "error": {
                "code": code,
                "message": message,
                "details": details,
            },
        }
        return response

    logger.exception("Unhandled API exception in %s", context.get("view"), exc_info=exc)
    return Response(
        {
            "success": False,
            "error": {
                "code": "internal_server_error",
                "message": "An unexpected internal server error occurred.",
                "details": None,
            },
        },
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )
