"""AppConfig for departments application."""

from django.apps import AppConfig


class DepartmentsConfig(AppConfig):
    """Configuration for Departments & Designations."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.departments"
    verbose_name = "Departments & Designations"
