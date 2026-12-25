"""Serializers for attendance records and HR attendance management."""

from rest_framework import serializers

from apps.attendance.models import AttendanceRecord


class AttendanceRecordSerializer(serializers.ModelSerializer):
    """Serializer for daily attendance records."""

    employee_name = serializers.CharField(source="employee.full_name", read_only=True)
    employee_code = serializers.CharField(source="employee.employee_code", read_only=True)
    department_name = serializers.CharField(source="employee.department.name", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    duration = serializers.CharField(source="duration_display", read_only=True)

    class Meta:
        model = AttendanceRecord
        fields = (
            "id",
            "employee",
            "employee_code",
            "employee_name",
            "department_name",
            "date",
            "check_in_time",
            "check_out_time",
            "work_hours",
            "duration",
            "status",
            "status_display",
            "notes",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "work_hours", "created_at", "updated_at")

    def validate(self, attrs: dict) -> dict:
        check_in = attrs.get("check_in_time", getattr(self.instance, "check_in_time", None))
        check_out = attrs.get("check_out_time", getattr(self.instance, "check_out_time", None))
        if check_out and not check_in:
            raise serializers.ValidationError(
                {"check_out_time": "Check-in time is required before check-out."}
            )
        if check_in and check_out and check_out <= check_in:
            raise serializers.ValidationError(
                {"check_out_time": "Check-out time must be after check-in time."}
            )
        return attrs


class AttendanceNoteSerializer(serializers.Serializer):
    """Optional note payload for employee check-in / check-out actions."""

    notes = serializers.CharField(required=False, allow_blank=True, default="")
