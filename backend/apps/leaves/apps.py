"""AppConfig for leaves application."""

from django.apps import AppConfig


class LeavesConfig(AppConfig):
    """Configuration for Leave Management."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.leaves"
    verbose_name = "Leave Management"
