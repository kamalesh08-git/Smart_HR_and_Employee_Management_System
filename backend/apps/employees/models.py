"""Employee profile model and employment lifecycle definitions."""

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

from apps.core.models import TimeStampedModel


class Employee(TimeStampedModel):
    """Core employee profile linked optionally/one-to-one with a system User."""

    class EmploymentType(models.TextChoices):
        FULL_TIME = "FULL_TIME", "Full Time"
        PART_TIME = "PART_TIME", "Part Time"
        CONTRACT = "CONTRACT", "Contract"
        INTERN = "INTERN", "Intern"

    class EmploymentStatus(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        ON_LEAVE = "ON_LEAVE", "On Leave"
        PROBATION = "PROBATION", "Probation"
        RESIGNED = "RESIGNED", "Resigned"
        TERMINATED = "TERMINATED", "Terminated"
        INACTIVE = "INACTIVE", "Inactive"

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="employee_profile",
    )
    employee_code = models.CharField(max_length=30, unique=True, db_index=True, blank=True)
    first_name = models.CharField(max_length=150)
    last_name = models.CharField(max_length=150, blank=True, default="")
    email = models.EmailField(unique=True, max_length=254, db_index=True)
    phone = models.CharField(max_length=20, blank=True, default="")
    department = models.ForeignKey(
        "departments.Department",
        on_delete=models.PROTECT,
        related_name="employees",
    )
    designation = models.ForeignKey(
        "departments.Designation",
        on_delete=models.PROTECT,
        related_name="employees",
    )
    manager = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="direct_reports",
    )
    date_of_birth = models.DateField(null=True, blank=True)
    date_of_joining = models.DateField(null=True, blank=True)
    employment_type = models.CharField(
        max_length=20,
        choices=EmploymentType.choices,
        default=EmploymentType.FULL_TIME,
    )
    employment_status = models.CharField(
        max_length=20,
        choices=EmploymentStatus.choices,
        default=EmploymentStatus.ACTIVE,
        db_index=True,
    )
    is_active = models.BooleanField(default=True, db_index=True)
    address = models.TextField(blank=True, default="")
    emergency_contact_name = models.CharField(max_length=150, blank=True, default="")
    emergency_contact_phone = models.CharField(max_length=20, blank=True, default="")

    class Meta:
        db_table = "employees_employee"
        ordering = ["employee_code", "id"]
        indexes = [
            models.Index(fields=["department", "employment_status"], name="idx_emp_dept_status"),
            models.Index(fields=["is_active", "employment_status"], name="idx_emp_active_status"),
        ]

    def clean(self) -> None:
        if self.pk and self.manager_id == self.pk:
            raise ValidationError({"manager": "An employee cannot report to themselves."})
        if self.date_of_birth and self.date_of_joining and self.date_of_joining < self.date_of_birth:
            raise ValidationError({"date_of_joining": "Date of joining cannot precede date of birth."})

    def save(self, *args, **kwargs) -> None:
        if self.email:
            self.email = self.email.strip().lower()
        super().save(*args, **kwargs)
        if not self.employee_code:
            self.employee_code = f"EMP{self.pk:03d}"
            super().save(update_fields=["employee_code", "updated_at"])

    @property
    def full_name(self) -> str:
        """Return full employee name."""
        return f"{self.first_name} {self.last_name}".strip()

    def __str__(self) -> str:
        return f"{self.employee_code} - {self.full_name}"
