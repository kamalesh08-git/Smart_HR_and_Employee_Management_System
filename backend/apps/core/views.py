"""Core views including the service health-check endpoint."""

from django.db import OperationalError, connections
from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.serializers import HealthCheckResponseSerializer


class HealthCheckView(APIView):
    """Return service and PostgreSQL connectivity status without exposing secrets."""

    permission_classes = (AllowAny,)
    authentication_classes = ()

    @extend_schema(
        summary="Service Health Check",
        description="Verifies API availability and PostgreSQL database connectivity.",
        responses={
            200: OpenApiResponse(
                response=HealthCheckResponseSerializer,
                description="Service and database are healthy.",
            ),
            503: OpenApiResponse(
                response=HealthCheckResponseSerializer,
                description="Service is running but database connectivity failed.",
            ),
        },
        tags=["System"],
    )
    def get(self, request, *args, **kwargs) -> Response:
        """Check PostgreSQL connectivity via a lightweight SELECT 1 query."""
        db_connected = False
        try:
            connection = connections["default"]
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1;")
                cursor.fetchone()
            db_connected = True
        except OperationalError:
            db_connected = False
        except Exception:
            db_connected = False

        payload = {
            "status": "healthy" if db_connected else "unhealthy",
            "service": "Smart HR & Employee Management API",
            "version": getattr(request, "version", None) or "v1",
            "database": "connected" if db_connected else "disconnected",
        }
        http_status = (
            status.HTTP_200_OK
            if db_connected
            else status.HTTP_503_SERVICE_UNAVAILABLE
        )
        return Response(payload, status=http_status)
