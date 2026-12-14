"""AppConfig for core application."""

from django.apps import AppConfig


class CoreConfig(AppConfig):
    """Configuration for shared core infrastructure."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.core"
    verbose_name = "Core"
