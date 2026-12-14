"""Serializers for core infrastructure endpoints."""

from rest_framework import serializers


class HealthCheckResponseSerializer(serializers.Serializer):
    """Schema representation for the service health-check response."""

    status = serializers.ChoiceField(choices=["healthy", "unhealthy"])
    service = serializers.CharField()
    version = serializers.CharField()
    database = serializers.ChoiceField(choices=["connected", "disconnected"])
