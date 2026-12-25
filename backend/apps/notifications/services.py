"""Service helpers for emitting in-app notifications."""

from apps.notifications.models import Notification


def create_notification(
    *,
    recipient,
    title: str,
    message: str,
    notification_type: str = Notification.NotificationType.SYSTEM,
    reference_type: str = "",
    reference_id: int | None = None,
) -> Notification | None:
    """Create a notification record when the recipient user exists."""
    if recipient is None:
        return None
    return Notification.objects.create(
        recipient=recipient,
        title=title,
        message=message,
        notification_type=notification_type,
        reference_type=reference_type,
        reference_id=reference_id,
    )
