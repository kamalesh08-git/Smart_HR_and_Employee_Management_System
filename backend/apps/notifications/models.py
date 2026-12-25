"""Notification model for in-app alerts across leave, payroll, attendance, and system events."""

from django.conf import settings
from django.db import models

from apps.core.models import TimeStampedModel


class Notification(TimeStampedModel):
    """In-app notification delivered to a specific user."""

    class NotificationType(models.TextChoices):
        LEAVE = "LEAVE", "Leave"
        PAYROLL = "PAYROLL", "Payroll"
        ATTENDANCE = "ATTENDANCE", "Attendance"
        SYSTEM = "SYSTEM", "System"

    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notifications",
    )
    title = models.CharField(max_length=200)
    message = models.TextField()
    notification_type = models.CharField(
        max_length=20,
        choices=NotificationType.choices,
        default=NotificationType.SYSTEM,
        db_index=True,
    )
    is_read = models.BooleanField(default=False, db_index=True)
    read_at = models.DateTimeField(null=True, blank=True)
    reference_type = models.CharField(max_length=50, blank=True, default="")
    reference_id = models.BigIntegerField(null=True, blank=True)

    class Meta:
        db_table = "notifications_notification"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["recipient", "is_read", "created_at"], name="idx_notif_recip_read"),
        ]

    def __str__(self) -> str:
        return f"{self.recipient.email} - {self.title}"
