"""AppConfig for employees application."""

from django.apps import AppConfig


class EmployeesConfig(AppConfig):
    """Configuration for Employees."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.employees"
    verbose_name = "Employees"
