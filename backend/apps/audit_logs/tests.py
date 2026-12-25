"""Tests for AuditLog secret redaction and Administrator-only access."""

import pytest
from rest_framework import status
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.audit_logs.models import AuditLog
from apps.audit_logs.services import _sanitize_changes, record_audit_log


class TestAuditLogRedactionUnit:
    """Non-DB unit tests verifying sensitive credential redaction in audit payloads."""

    def test_sanitize_changes_redacts_passwords_and_tokens(self) -> None:
        cleaned = _sanitize_changes(
            {
                "email": "user@example.com",
                "password": "SuperSecretPassword",
                "refresh": "jwt-refresh-token",
                "nested": {"token": "abc", "role": "EMPLOYEE"},
            }
        )
        assert cleaned["email"] == "user@example.com"
        assert cleaned["password"] == "[REDACTED]"
        assert cleaned["refresh"] == "[REDACTED]"
        assert cleaned["nested"]["token"] == "[REDACTED]"
        assert cleaned["nested"]["role"] == "EMPLOYEE"


@pytest.mark.django_db
class TestAuditLogsAPI:
    """DB integration tests verifying audit logs are restricted to Administrators."""

    def test_only_admin_can_access_audit_logs(self) -> None:
        client = APIClient()
        admin = User.objects.create_superuser(email="admin@ex.com", password="Password123!")
        hr = User.objects.create_user(email="hr@ex.com", password="Password123!", role=User.Role.HR_MANAGER)
        emp = User.objects.create_user(email="emp@ex.com", password="Password123!", role=User.Role.EMPLOYEE)

        record_audit_log(
            actor=admin,
            action=AuditLog.Action.CREATE,
            entity_type="User",
            entity_id=hr.pk,
            changes={"password": "should-never-appear"},
        )

        client.force_authenticate(user=emp)
        assert client.get("/api/v1/audit-logs/").status_code == status.HTTP_403_FORBIDDEN

        client.force_authenticate(user=hr)
        assert client.get("/api/v1/audit-logs/").status_code == status.HTTP_403_FORBIDDEN

        client.force_authenticate(user=admin)
        res = client.get("/api/v1/audit-logs/")
        assert res.status_code == status.HTTP_200_OK
        assert res.json()["count"] == 1
        assert res.json()["results"][0]["changes"]["password"] == "[REDACTED]"
