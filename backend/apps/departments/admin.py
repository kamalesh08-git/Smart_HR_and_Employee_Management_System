"""Admin registration for departments and designations."""

from django.contrib import admin

from apps.departments.models import Department, Designation


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ("id", "code", "name", "is_active", "created_at")
    search_fields = ("code", "name")
    list_filter = ("is_active",)


@admin.register(Designation)
class DesignationAdmin(admin.ModelAdmin):
    list_display = ("id", "code", "title", "department", "level", "is_active")
    search_fields = ("code", "title")
    list_filter = ("is_active", "department")
