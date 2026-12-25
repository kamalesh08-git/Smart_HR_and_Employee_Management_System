"""Automated tests for core infrastructure, API foundation, RBAC, and health check."""

from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest
from django.db import OperationalError
from rest_framework import status
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.test import APIClient

from apps.core.exceptions import custom_exception_handler
from apps.core.permissions import (
    IsAdmin,
    IsAdminOrHRManager,
    IsEmployee,
    IsHRManager,
    IsOwnerOrAdminOrHRManager,
)


class TestHealthCheckEndpoint:
    """Tests for GET /api/v1/health/."""

    def test_health_check_returns_200_when_database_connected(self) -> None:
        client = APIClient()
        mock_cursor = MagicMock()
        mock_cursor.__enter__.return_value = mock_cursor
        mock_cursor.fetchone.return_value = (1,)
        mock_conn = MagicMock()
        mock_conn.cursor.return_value = mock_cursor

        with patch("apps.core.views.connections", {"default": mock_conn}):
            response = client.get("/api/v1/health/")

        assert response.status_code == status.HTTP_200_OK
        assert response.json() == {
            "status": "healthy",
            "service": "Smart HR & Employee Management API",
            "version": "v1",
            "database": "connected",
        }

    def test_health_check_returns_503_when_database_disconnected(self) -> None:
        client = APIClient()
        mock_conn = MagicMock()
        mock_conn.cursor.side_effect = OperationalError("connection refused")

        with patch("apps.core.views.connections", {"default": mock_conn}):
            response = client.get("/api/v1/health/")

        assert response.status_code == status.HTTP_503_SERVICE_UNAVAILABLE
        body = response.json()
        assert body == {
            "status": "unhealthy",
            "service": "Smart HR & Employee Management API",
            "version": "v1",
            "database": "disconnected",
        }
        assert "connection refused" not in str(body)


class TestOpenAPIDocumentation:
    """Tests for OpenAPI schema and Swagger UI endpoints."""

    def test_schema_endpoint_returns_openapi_document(self) -> None:
        client = APIClient()
        response = client.get("/api/schema/")

        assert response.status_code == status.HTTP_200_OK
        for expected_path in (
            b"/api/v1/health/",
            b"/api/v1/auth/login/",
            b"/api/v1/users/",
            b"/api/v1/departments/",
            b"/api/v1/designations/",
            b"/api/v1/employees/",
            b"/api/v1/attendance/check-in/",
            b"/api/v1/leaves/requests/",
            b"/api/v1/payroll/generate/",
            b"/api/v1/analytics/dashboard/",
            b"/api/v1/reports/employees/csv/",
            b"/api/v1/notifications/",
            b"/api/v1/audit-logs/",
        ):
            assert expected_path in response.content

    def test_swagger_docs_endpoint_returns_html(self) -> None:
        client = APIClient()
        response = client.get("/api/docs/")

        assert response.status_code == status.HTTP_200_OK
        assert b"swagger-ui" in response.content.lower()


class TestCustomExceptionHandler:
    """Tests for standardized DRF JSON error responses."""

    def test_validation_error_format(self) -> None:
        exc = ValidationError({"email": ["Enter a valid email address."]})
        response = custom_exception_handler(exc, {"view": None, "request": None})

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.data == {
            "success": False,
            "error": {
                "code": "validation_error",
                "message": "Request validation failed.",
                "details": {"email": ["Enter a valid email address."]},
            },
        }

    def test_permission_denied_format(self) -> None:
        exc = PermissionDenied("You do not have permission to perform this action.")
        response = custom_exception_handler(exc, {"view": None, "request": None})

        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert response.data["success"] is False
        assert response.data["error"]["code"] == "permission_denied"

    def test_unhandled_exception_returns_500_without_leaking_details(self) -> None:
        response = custom_exception_handler(
            RuntimeError("internal secret traceback"),
            {"view": None, "request": None},
        )

        assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
        assert response.data == {
            "success": False,
            "error": {
                "code": "internal_server_error",
                "message": "An unexpected internal server error occurred.",
                "details": None,
            },
        }


class TestRBACPermissions:
    """Unit tests for role-based permission classes."""

    @staticmethod
    def _make_request(role: str | None, authenticated: bool = True, active: bool = True, superuser: bool = False):
        user = SimpleNamespace(
            role=role,
            is_authenticated=authenticated,
            is_active=active,
            is_superuser=superuser,
        )
        return SimpleNamespace(user=user)

    def test_role_permissions_enforce_expected_roles(self) -> None:
        admin_req = self._make_request("ADMIN")
        hr_req = self._make_request("HR_MANAGER")
        emp_req = self._make_request("EMPLOYEE")
        inactive_admin_req = self._make_request("ADMIN", active=False)
        anon_req = self._make_request(None, authenticated=False)

        assert IsAdmin().has_permission(admin_req, None) is True
        assert IsAdmin().has_permission(hr_req, None) is False
        assert IsAdmin().has_permission(inactive_admin_req, None) is False
        assert IsAdmin().has_permission(anon_req, None) is False

        assert IsHRManager().has_permission(hr_req, None) is True
        assert IsHRManager().has_permission(emp_req, None) is False

        assert IsEmployee().has_permission(emp_req, None) is True
        assert IsEmployee().has_permission(hr_req, None) is False

        assert IsAdminOrHRManager().has_permission(admin_req, None) is True
        assert IsAdminOrHRManager().has_permission(hr_req, None) is True
        assert IsAdminOrHRManager().has_permission(emp_req, None) is False

    def test_object_owner_or_hr_admin_permission(self) -> None:
        emp_user = SimpleNamespace(id=10, role="EMPLOYEE", is_authenticated=True, is_active=True, is_superuser=False)
        other_user = SimpleNamespace(id=11, role="EMPLOYEE", is_authenticated=True, is_active=True, is_superuser=False)
        hr_user = SimpleNamespace(id=2, role="HR_MANAGER", is_authenticated=True, is_active=True, is_superuser=False)

        owned_obj = SimpleNamespace(user=emp_user)
        perm = IsOwnerOrAdminOrHRManager()

        assert perm.has_object_permission(SimpleNamespace(user=emp_user), None, owned_obj) is True
        assert perm.has_object_permission(SimpleNamespace(user=other_user), None, owned_obj) is False
        assert perm.has_object_permission(SimpleNamespace(user=hr_user), None, owned_obj) is True


@pytest.mark.django_db
class TestHealthCheckLiveDatabase:
    """Database-dependent verification of GET /api/v1/health/ against live PostgreSQL."""

    def test_health_check_returns_200_with_live_database(self) -> None:
        client = APIClient()
        response = client.get("/api/v1/health/")

        assert response.status_code == status.HTTP_200_OK
        assert response.json() == {
            "status": "healthy",
            "service": "Smart HR & Employee Management API",
            "version": "v1",
            "database": "connected",
        }
