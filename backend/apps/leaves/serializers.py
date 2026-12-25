"""Serializers for leave types, balances, applications, and review actions."""

from decimal import Decimal

from django.utils import timezone
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from apps.employees.models import Employee
from apps.leaves.models import LeaveBalance, LeaveRequest, LeaveType


@extend_schema_field(OpenApiTypes.STR)
class FlexibleLeaveTypeField(serializers.Field):
    """Accept a LeaveType primary key, code, or name."""

    def to_internal_value(self, data) -> LeaveType:
        if isinstance(data, LeaveType):
            return data
        if isinstance(data, int) or (isinstance(data, str) and data.isdigit()):
            lt = LeaveType.objects.filter(pk=int(data), is_active=True).first()
            if lt:
                return lt
        if isinstance(data, str) and data.strip():
            cleaned = data.strip()
            lt = (
                LeaveType.objects.filter(name__iexact=cleaned, is_active=True).first()
                or LeaveType.objects.filter(code__iexact=cleaned, is_active=True).first()
            )
            if lt:
                return lt
        raise serializers.ValidationError("Leave type not found or inactive.")

    def to_representation(self, value: LeaveType) -> int:
        return value.pk


class LeaveTypeSerializer(serializers.ModelSerializer):
    """Serializer for LeaveType configuration."""

    class Meta:
        model = LeaveType
        fields = (
            "id",
            "code",
            "name",
            "default_days_per_year",
            "is_paid",
            "carry_forward_allowed",
            "max_carry_forward_days",
            "is_active",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")
        extra_kwargs = {"code": {"required": False, "allow_blank": True}}


class LeaveBalanceSerializer(serializers.ModelSerializer):
    """Serializer for employee annual leave balances."""

    leave_type_name = serializers.CharField(source="leave_type.name", read_only=True)
    leave_type_code = serializers.CharField(source="leave_type.code", read_only=True)
    employee_code = serializers.CharField(source="employee.employee_code", read_only=True)
    employee_name = serializers.CharField(source="employee.full_name", read_only=True)

    class Meta:
        model = LeaveBalance
        fields = (
            "id",
            "employee",
            "employee_code",
            "employee_name",
            "leave_type",
            "leave_type_code",
            "leave_type_name",
            "year",
            "allocated_days",
            "used_days",
            "remaining_days",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "remaining_days", "created_at", "updated_at")


class LeaveRequestSerializer(serializers.ModelSerializer):
    """Serializer for listing and creating leave requests."""

    leave_type = FlexibleLeaveTypeField()
    leave_type_name = serializers.CharField(source="leave_type.name", read_only=True)
    employee_name = serializers.CharField(source="employee.full_name", read_only=True)
    employee_code = serializers.CharField(source="employee.employee_code", read_only=True)
    department_name = serializers.CharField(source="employee.department.name", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    rejection_reason = serializers.CharField(source="review_comment", read_only=True)
    reviewed_by_email = serializers.EmailField(source="reviewed_by.email", read_only=True, default=None)

    from_date = serializers.DateField(write_only=True, required=False)
    to_date = serializers.DateField(write_only=True, required=False)
    start_date = serializers.DateField(required=False)
    end_date = serializers.DateField(required=False)

    class Meta:
        model = LeaveRequest
        fields = (
            "id",
            "employee",
            "employee_code",
            "employee_name",
            "department_name",
            "leave_type",
            "leave_type_name",
            "start_date",
            "end_date",
            "from_date",
            "to_date",
            "total_days",
            "reason",
            "status",
            "status_display",
            "reviewed_by",
            "reviewed_by_email",
            "reviewed_at",
            "review_comment",
            "rejection_reason",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "employee",
            "total_days",
            "status",
            "reviewed_by",
            "reviewed_at",
            "review_comment",
            "created_at",
            "updated_at",
        )

    def validate(self, attrs: dict) -> dict:
        start_date = attrs.get("start_date") or attrs.pop("from_date", None)
        end_date = attrs.get("end_date") or attrs.pop("to_date", None)

        if not start_date or not end_date:
            raise serializers.ValidationError("Both start_date and end_date are required.")

        if end_date < start_date:
            raise serializers.ValidationError({"end_date": "To Date cannot be earlier than From Date."})

        today = timezone.localdate()
        if start_date < today:
            raise serializers.ValidationError({"start_date": "Please select today or a future date."})

        reason = (attrs.get("reason") or "").strip()
        if not reason:
            raise serializers.ValidationError({"reason": "Please enter a reason for leave."})

        request = self.context["request"]
        employee = Employee.objects.filter(user=request.user).first()
        if not employee:
            raise serializers.ValidationError(
                "No employee profile is linked to your user account."
            )

        total_days = Decimal((end_date - start_date).days + 1)

        overlapping = LeaveRequest.objects.filter(
            employee=employee,
            status__in=[LeaveRequest.Status.PENDING, LeaveRequest.Status.APPROVED],
            start_date__lte=end_date,
            end_date__gte=start_date,
        ).exists()
        if overlapping:
            raise serializers.ValidationError(
                "You already have a pending or approved leave request overlapping these dates."
            )

        leave_type: LeaveType = attrs["leave_type"]
        balance, _ = LeaveBalance.objects.get_or_create(
            employee=employee,
            leave_type=leave_type,
            year=start_date.year,
            defaults={
                "allocated_days": Decimal(leave_type.default_days_per_year),
                "used_days": Decimal("0.00"),
                "remaining_days": Decimal(leave_type.default_days_per_year),
            },
        )
        if balance.remaining_days < total_days:
            raise serializers.ValidationError(
                f"Insufficient {leave_type.name} balance. Available: {balance.remaining_days} days, requested: {total_days} days."
            )

        attrs["employee"] = employee
        attrs["start_date"] = start_date
        attrs["end_date"] = end_date
        attrs["total_days"] = total_days
        attrs["reason"] = reason
        return attrs


class LeaveRejectSerializer(serializers.Serializer):
    """Payload requiring a rejection reason when rejecting a leave request."""

    rejection_reason = serializers.CharField(required=False, allow_blank=True)
    review_comment = serializers.CharField(required=False, allow_blank=True)

    def validate(self, attrs: dict) -> dict:
        comment = (attrs.get("rejection_reason") or attrs.get("review_comment") or "").strip()
        if not comment:
            raise serializers.ValidationError(
                {"rejection_reason": "Please enter a rejection reason."}
            )
        attrs["comment"] = comment
        return attrs


class LeaveApproveSerializer(serializers.Serializer):
    """Optional comment payload when approving a leave request."""

    review_comment = serializers.CharField(required=False, allow_blank=True, default="")
