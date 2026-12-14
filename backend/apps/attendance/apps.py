"""AppConfig for attendance application."""

from django.apps import AppConfig


class AttendanceConfig(AppConfig):
    """Configuration for Attendance."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.attendance"
    verbose_name = "Attendance"
