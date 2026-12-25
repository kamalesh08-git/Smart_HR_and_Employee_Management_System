"""Admin registration for Employee profiles."""

from django.contrib import admin

from apps.employees.models import Employee


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ("employee_code", "first_name", "last_name", "email", "department", "designation", "employment_status", "is_active")
    search_fields = ("employee_code", "first_name", "last_name", "email")
    list_filter = ("department", "employment_status", "is_active")
