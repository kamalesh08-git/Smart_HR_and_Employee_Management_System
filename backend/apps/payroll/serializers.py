"""Serializers for salary structures, payroll records, and payroll generation."""

import calendar
from decimal import Decimal

from rest_framework import serializers

from apps.payroll.models import PayrollRecord, SalaryStructure


class SalaryStructureSerializer(serializers.ModelSerializer):
    """Serializer for employee configurable salary structure."""

    employee_code = serializers.CharField(source="employee.employee_code", read_only=True)
    employee_name = serializers.CharField(source="employee.full_name", read_only=True)
    department_name = serializers.CharField(source="employee.department.name", read_only=True)
    designation_name = serializers.CharField(source="employee.designation.title", read_only=True)
    gross_salary = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)
    net_salary = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)

    class Meta:
        model = SalaryStructure
        fields = (
            "id",
            "employee",
            "employee_code",
            "employee_name",
            "department_name",
            "designation_name",
            "basic_salary",
            "allowances",
            "deductions",
            "gross_salary",
            "net_salary",
            "currency",
            "effective_from",
            "is_active",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")

    def validate(self, attrs: dict) -> dict:
        basic = attrs.get("basic_salary", getattr(self.instance, "basic_salary", Decimal("0.00")))
        allowances = attrs.get("allowances", getattr(self.instance, "allowances", Decimal("0.00")))
        deductions = attrs.get("deductions", getattr(self.instance, "deductions", Decimal("0.00")))
        if basic < 0 or allowances < 0 or deductions < 0:
            raise serializers.ValidationError("Salary components cannot be negative.")
        if deductions > (basic + allowances):
            raise serializers.ValidationError({"deductions": "Deductions cannot exceed gross salary."})
        return attrs


class PayrollRecordSerializer(serializers.ModelSerializer):
    """Serializer for monthly payroll records and payslip details."""

    employee_code = serializers.CharField(source="employee.employee_code", read_only=True)
    employee_name = serializers.CharField(source="employee.full_name", read_only=True)
    department_name = serializers.CharField(source="employee.department.name", read_only=True)
    designation_name = serializers.CharField(source="employee.designation.title", read_only=True)
    currency = serializers.CharField(source="salary_structure.currency", read_only=True)
    status = serializers.CharField(source="get_payment_status_display", read_only=True)
    month_label = serializers.SerializerMethodField()

    class Meta:
        model = PayrollRecord
        fields = (
            "id",
            "employee",
            "employee_code",
            "employee_name",
            "department_name",
            "designation_name",
            "salary_structure",
            "pay_period_month",
            "pay_period_year",
            "month_label",
            "working_days",
            "payable_days",
            "basic_salary",
            "allowances",
            "gross_salary",
            "total_deductions",
            "net_salary",
            "currency",
            "payment_status",
            "status",
            "paid_at",
            "generated_by",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields

    def get_month_label(self, obj: PayrollRecord) -> str:
        return f"{calendar.month_name[obj.pay_period_month]} {obj.pay_period_year}"


class GeneratePayrollSerializer(serializers.Serializer):
    """Input serializer for generating monthly payroll runs."""

    month = serializers.IntegerField(min_value=1, max_value=12)
    year = serializers.IntegerField(min_value=2000, max_value=2100)
    working_days = serializers.IntegerField(min_value=1, max_value=31, default=22)
    department = serializers.CharField(required=False, allow_blank=True)
    employee_ids = serializers.ListField(
        child=serializers.IntegerField(min_value=1),
        required=False,
        allow_empty=True,
    )
