"""AppConfig for analytics application."""

from django.apps import AppConfig


class AnalyticsConfig(AppConfig):
    """Configuration for Dashboard & Analytics."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.analytics"
    verbose_name = "Dashboard & Analytics"
