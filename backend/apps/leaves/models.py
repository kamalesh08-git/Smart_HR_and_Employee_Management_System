"""Leave management models: leave types, balances, and requests."""

from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

from apps.core.models import TimeStampedModel


class LeaveType(TimeStampedModel):
    """Configurable leave category (e.g., Casual Leave, Sick Leave, Earned Leave)."""

    name = models.CharField(max_length=80, unique=True)
    code = models.CharField(max_length=20, unique=True, db_index=True, blank=True)
    default_days_per_year = models.PositiveIntegerField(default=12)
    is_paid = models.BooleanField(default=True)
    carry_forward_allowed = models.BooleanField(default=False)
    max_carry_forward_days = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        db_table = "leaves_leavetype"
        ordering = ["name"]

    def save(self, *args, **kwargs) -> None:
        super().save(*args, **kwargs)
        if not self.code:
            self.code = f"LV{self.pk:03d}"
            super().save(update_fields=["code", "updated_at"])

    def __str__(self) -> str:
        return self.name


class LeaveBalance(TimeStampedModel):
    """Annual leave entitlement and remaining days per employee and leave type."""

    employee = models.ForeignKey(
        "employees.Employee",
        on_delete=models.CASCADE,
        related_name="leave_balances",
    )
    leave_type = models.ForeignKey(
        LeaveType,
        on_delete=models.PROTECT,
        related_name="balances",
    )
    year = models.PositiveIntegerField(db_index=True)
    allocated_days = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal("0.00"))
    used_days = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal("0.00"))
    remaining_days = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal("0.00"))

    class Meta:
        db_table = "leaves_leavebalance"
        ordering = ["-year", "leave_type__name"]
        constraints = [
            models.UniqueConstraint(
                fields=["employee", "leave_type", "year"],
                name="uq_leave_balance_emp_type_year",
            )
        ]

    def clean(self) -> None:
        if self.allocated_days < 0 or self.used_days < 0 or self.remaining_days < 0:
            raise ValidationError("Leave balance days cannot be negative.")

    def recalculate_remaining(self) -> None:
        """Keep remaining_days synchronized with allocated and used days."""
        self.remaining_days = max(Decimal("0.00"), self.allocated_days - self.used_days)

    def save(self, *args, **kwargs) -> None:
        self.recalculate_remaining()
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f"{self.employee.employee_code} - {self.leave_type.name} ({self.year}): {self.remaining_days}"


class LeaveRequest(TimeStampedModel):
    """Employee leave application and approval workflow record."""

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        APPROVED = "APPROVED", "Approved"
        REJECTED = "REJECTED", "Rejected"
        CANCELLED = "CANCELLED", "Cancelled"

    employee = models.ForeignKey(
        "employees.Employee",
        on_delete=models.CASCADE,
        related_name="leave_requests",
    )
    leave_type = models.ForeignKey(
        LeaveType,
        on_delete=models.PROTECT,
        related_name="requests",
    )
    start_date = models.DateField(db_index=True)
    end_date = models.DateField(db_index=True)
    total_days = models.DecimalField(max_digits=5, decimal_places=2)
    reason = models.TextField()
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
        db_index=True,
    )
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_leave_requests",
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    review_comment = models.TextField(blank=True, default="")

    class Meta:
        db_table = "leaves_leaverequest"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["employee", "status"], name="idx_leave_emp_status"),
            models.Index(fields=["start_date", "end_date"], name="idx_leave_dates"),
        ]

    def clean(self) -> None:
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValidationError({"end_date": "End date cannot be earlier than start date."})
        if self.total_days is not None and self.total_days <= Decimal("0.00"):
            raise ValidationError({"total_days": "Total days must be greater than zero."})

    def __str__(self) -> str:
        return f"{self.employee.employee_code} - {self.leave_type.name} ({self.start_date}..{self.end_date})"
