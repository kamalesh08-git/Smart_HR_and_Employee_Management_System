"""Admin registration for attendance records."""

from django.contrib import admin

from apps.attendance.models import AttendanceRecord


@admin.register(AttendanceRecord)
class AttendanceRecordAdmin(admin.ModelAdmin):
    list_display = ("employee", "date", "check_in_time", "check_out_time", "work_hours", "status")
    search_fields = ("employee__employee_code", "employee__first_name", "employee__last_name")
    list_filter = ("status", "date")
