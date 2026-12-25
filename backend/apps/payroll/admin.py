"""Admin registration for payroll models."""

from django.contrib import admin

from apps.payroll.models import PayrollRecord, SalaryStructure


@admin.register(SalaryStructure)
class SalaryStructureAdmin(admin.ModelAdmin):
    list_display = ("employee", "basic_salary", "allowances", "deductions", "currency", "is_active")
    search_fields = ("employee__employee_code", "employee__first_name", "employee__last_name")


@admin.register(PayrollRecord)
class PayrollRecordAdmin(admin.ModelAdmin):
    list_display = ("employee", "pay_period_year", "pay_period_month", "net_salary", "payment_status")
    list_filter = ("pay_period_year", "pay_period_month", "payment_status")
