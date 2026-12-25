"""Serializers for in-app notifications."""

from rest_framework import serializers

from apps.notifications.models import Notification


class NotificationSerializer(serializers.ModelSerializer):
    """Serializer for user notifications."""

    class Meta:
        model = Notification
        fields = (
            "id",
            "title",
            "message",
            "notification_type",
            "is_read",
            "read_at",
            "reference_type",
            "reference_id",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields
