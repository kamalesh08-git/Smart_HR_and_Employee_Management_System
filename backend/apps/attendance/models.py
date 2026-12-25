"""Attendance tracking models with timezone-aware timestamps and work hours calculation."""

from decimal import Decimal, ROUND_HALF_UP

from django.core.exceptions import ValidationError
from django.db import models

from apps.core.models import TimeStampedModel


class AttendanceRecord(TimeStampedModel):
    """Daily attendance record for an employee."""

    class Status(models.TextChoices):
        PRESENT = "PRESENT", "Present"
        ABSENT = "ABSENT", "Absent"
        HALF_DAY = "HALF_DAY", "Half Day"
        LATE = "LATE", "Late"
        ON_LEAVE = "ON_LEAVE", "On Leave"
        HOLIDAY = "HOLIDAY", "Holiday"

    employee = models.ForeignKey(
        "employees.Employee",
        on_delete=models.CASCADE,
        related_name="attendance_records",
    )
    date = models.DateField(db_index=True)
    check_in_time = models.DateTimeField(null=True, blank=True)
    check_out_time = models.DateTimeField(null=True, blank=True)
    work_hours = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal("0.00"),
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PRESENT,
        db_index=True,
    )
    notes = models.TextField(blank=True, default="")

    class Meta:
        db_table = "attendance_attendancerecord"
        ordering = ["-date", "-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["employee", "date"],
                name="uq_attendance_employee_date",
            )
        ]
        indexes = [
            models.Index(fields=["date", "status"], name="idx_att_date_status"),
        ]

    def clean(self) -> None:
        if self.check_in_time and self.check_out_time and self.check_out_time <= self.check_in_time:
            raise ValidationError({"check_out_time": "Check-out time must be after check-in time."})
        if self.work_hours < Decimal("0.00"):
            raise ValidationError({"work_hours": "Work hours cannot be negative."})

    def compute_work_hours(self) -> Decimal:
        """Compute rounded hours worked between check-in and check-out."""
        if not self.check_in_time or not self.check_out_time:
            return Decimal("0.00")
        seconds = max(0.0, (self.check_out_time - self.check_in_time).total_seconds())
        hours = Decimal(str(seconds)) / Decimal("3600")
        return hours.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    @property
    def duration_display(self) -> str:
        """Return human-readable duration matching frontend expectations."""
        if self.check_in_time and not self.check_out_time:
            return "In progress"
        if not self.check_in_time or not self.check_out_time:
            return "-"
        total_minutes = max(0, int((self.check_out_time - self.check_in_time).total_seconds() // 60))
        hours, minutes = divmod(total_minutes, 60)
        return f"{hours}h {minutes:02d}m"

    def save(self, *args, **kwargs) -> None:
        if self.check_in_time and self.check_out_time and self.check_out_time > self.check_in_time:
            self.work_hours = self.compute_work_hours()
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f"{self.employee.employee_code} - {self.date} ({self.status})"
