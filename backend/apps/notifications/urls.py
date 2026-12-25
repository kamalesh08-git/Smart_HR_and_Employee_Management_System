"""URL routing for user notifications."""

from django.urls import path

from apps.notifications.views import (
    MarkAllNotificationsReadView,
    MarkNotificationReadView,
    NotificationListView,
    UnreadNotificationCountView,
)

urlpatterns = [
    path("notifications/", NotificationListView.as_view(), name="notification-list"),
    path("notifications/unread-count/", UnreadNotificationCountView.as_view(), name="notification-unread-count"),
    path("notifications/mark-all-read/", MarkAllNotificationsReadView.as_view(), name="notification-mark-all-read"),
    path("notifications/<int:pk>/read/", MarkNotificationReadView.as_view(), name="notification-mark-read"),
]
