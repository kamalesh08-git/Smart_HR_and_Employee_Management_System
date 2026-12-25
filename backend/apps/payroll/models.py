"""Payroll models: configurable salary structures and monthly payroll records."""

from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from apps.core.models import TimeStampedModel


class SalaryStructure(TimeStampedModel):
    """Configurable base salary, allowances, and deductions for an employee."""

    employee = models.OneToOneField(
        "employees.Employee",
        on_delete=models.CASCADE,
        related_name="salary_structure",
    )
    basic_salary = models.DecimalField(max_digits=12, decimal_places=2)
    allowances = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    deductions = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    currency = models.CharField(max_length=3, default="INR")
    effective_from = models.DateField(default=timezone.localdate)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "payroll_salarystructure"
        ordering = ["employee__employee_code"]

    def clean(self) -> None:
        if (
            self.basic_salary < Decimal("0.00")
            or self.allowances < Decimal("0.00")
            or self.deductions < Decimal("0.00")
        ):
            raise ValidationError("Salary components cannot be negative.")
        if self.deductions > (self.basic_salary + self.allowances):
            raise ValidationError({"deductions": "Deductions cannot exceed gross salary."})

    @property
    def gross_salary(self) -> Decimal:
        return self.basic_salary + self.allowances

    @property
    def net_salary(self) -> Decimal:
        return max(Decimal("0.00"), self.gross_salary - self.deductions)

    def __str__(self) -> str:
        return f"{self.employee.employee_code} Salary ({self.currency} {self.net_salary})"


class PayrollRecord(TimeStampedModel):
    """Monthly payroll snapshot generated from an employee's salary structure."""

    class PaymentStatus(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        FINALIZED = "FINALIZED", "Finalized"
        PAID = "PAID", "Paid"

    employee = models.ForeignKey(
        "employees.Employee",
        on_delete=models.PROTECT,
        related_name="payroll_records",
    )
    salary_structure = models.ForeignKey(
        SalaryStructure,
        on_delete=models.PROTECT,
        related_name="payroll_records",
    )
    pay_period_month = models.PositiveSmallIntegerField()
    pay_period_year = models.PositiveSmallIntegerField()
    working_days = models.PositiveSmallIntegerField(default=22)
    payable_days = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal("22.00"))
    basic_salary = models.DecimalField(max_digits=12, decimal_places=2)
    allowances = models.DecimalField(max_digits=12, decimal_places=2)
    gross_salary = models.DecimalField(max_digits=12, decimal_places=2)
    total_deductions = models.DecimalField(max_digits=12, decimal_places=2)
    net_salary = models.DecimalField(max_digits=12, decimal_places=2)
    payment_status = models.CharField(
        max_length=20,
        choices=PaymentStatus.choices,
        default=PaymentStatus.DRAFT,
        db_index=True,
    )
    paid_at = models.DateTimeField(null=True, blank=True)
    generated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="generated_payrolls",
    )

    class Meta:
        db_table = "payroll_payrollrecord"
        ordering = ["-pay_period_year", "-pay_period_month", "employee__employee_code"]
        constraints = [
            models.UniqueConstraint(
                fields=["employee", "pay_period_month", "pay_period_year"],
                name="uq_payroll_emp_month_year",
            )
        ]
        indexes = [
            models.Index(
                fields=["pay_period_year", "pay_period_month", "payment_status"],
                name="idx_payroll_period_status",
            )
        ]

    def clean(self) -> None:
        if not 1 <= self.pay_period_month <= 12:
            raise ValidationError({"pay_period_month": "Month must be between 1 and 12."})
        if self.net_salary < Decimal("0.00"):
            raise ValidationError({"net_salary": "Net salary cannot be negative."})

    def __str__(self) -> str:
        return (
            f"{self.employee.employee_code} - "
            f"{self.pay_period_year}-{self.pay_period_month:02d} ({self.payment_status})"
        )
