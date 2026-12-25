"""Tests for Notifications listing, unread count, and read state transitions."""

import pytest
from rest_framework import status
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.notifications.models import Notification
from apps.notifications.services import create_notification


@pytest.mark.django_db
class TestNotificationsAPI:
    """DB integration tests for user-scoped notifications."""

    def test_notification_listing_unread_count_and_mark_read(self) -> None:
        client = APIClient()
        u1 = User.objects.create_user(email="u1@ex.com", password="Password123!")
        u2 = User.objects.create_user(email="u2@ex.com", password="Password123!")
        n1 = create_notification(recipient=u1, title="Leave Approved", message="Approved")
        create_notification(recipient=u1, title="Payslip", message="Released", notification_type=Notification.NotificationType.PAYROLL)
        n_other = create_notification(recipient=u2, title="Other", message="Private")

        client.force_authenticate(user=u1)
        assert client.get("/api/v1/notifications/unread-count/").json()["unread_count"] == 2
        assert client.patch(f"/api/v1/notifications/{n_other.pk}/read/").status_code == status.HTTP_404_NOT_FOUND
        assert client.patch(f"/api/v1/notifications/{n1.pk}/read/").json()["is_read"] is True
        assert client.get("/api/v1/notifications/unread-count/").json()["unread_count"] == 1
        assert client.post("/api/v1/notifications/mark-all-read/").json()["marked_read"] == 1
        assert client.get("/api/v1/notifications/unread-count/").json()["unread_count"] == 0
