"""Audit log model for tracking critical administrative and security actions."""

from django.conf import settings
from django.db import models

from apps.core.models import TimeStampedModel


class AuditLog(TimeStampedModel):
    """Immutable audit log entry without storing secrets, passwords, or tokens."""

    class Action(models.TextChoices):
        CREATE = "CREATE", "Create"
        UPDATE = "UPDATE", "Update"
        DELETE = "DELETE", "Delete"
        DEACTIVATE = "DEACTIVATE", "Deactivate"
        LOGIN = "LOGIN", "Login"
        LOGOUT = "LOGOUT", "Logout"
        PASSWORD_CHANGE = "PASSWORD_CHANGE", "Password Change"
        APPROVE = "APPROVE", "Approve"
        REJECT = "REJECT", "Reject"
        PAYROLL_GENERATE = "PAYROLL_GENERATE", "Payroll Generate"
        PAYROLL_FINALIZE = "PAYROLL_FINALIZE", "Payroll Finalize"
        PAYROLL_RELEASE = "PAYROLL_RELEASE", "Payroll Release"
        EXPORT = "EXPORT", "Export"

    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="audit_logs",
    )
    action = models.CharField(max_length=30, choices=Action.choices, db_index=True)
    entity_type = models.CharField(max_length=100, db_index=True)
    entity_id = models.CharField(max_length=64, blank=True, default="")
    changes = models.JSONField(default=dict, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True, default="")

    class Meta:
        db_table = "audit_logs_auditlog"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["entity_type", "entity_id"], name="idx_audit_entity"),
            models.Index(fields=["actor", "created_at"], name="idx_audit_actor_time"),
        ]

    def __str__(self) -> str:
        actor_label = self.actor.email if self.actor else "system"
        return f"{actor_label} {self.action} {self.entity_type}:{self.entity_id}"
