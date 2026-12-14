"""AppConfig for audit_logs application."""

from django.apps import AppConfig


class AuditLogsConfig(AppConfig):
    """Configuration for Audit Logs & Reports."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.audit_logs"
    verbose_name = "Audit Logs & Reports"
