"""Models for organizational departments and job designations."""

from django.core.exceptions import ValidationError
from django.db import models

from apps.core.models import TimeStampedModel


class Department(TimeStampedModel):
    """Organizational department grouping employees and designations."""

    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=20, unique=True, db_index=True, blank=True)
    description = models.TextField(blank=True, default="")
    manager = models.ForeignKey(
        "employees.Employee",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="managed_departments",
    )
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        db_table = "departments_department"
        ordering = ["name"]

    def save(self, *args, **kwargs) -> None:
        super().save(*args, **kwargs)
        if not self.code:
            self.code = f"DEPT{self.pk:03d}"
            super().save(update_fields=["code", "updated_at"])

    def __str__(self) -> str:
        return f"{self.code} - {self.name}" if self.code else self.name


class Designation(TimeStampedModel):
    """Job designation / title optionally scoped to a department."""

    department = models.ForeignKey(
        Department,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="designations",
    )
    title = models.CharField(max_length=100)
    code = models.CharField(max_length=20, unique=True, db_index=True, blank=True)
    level = models.CharField(max_length=50, blank=True, default="")
    description = models.TextField(blank=True, default="")
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        db_table = "departments_designation"
        ordering = ["title"]
        constraints = [
            models.UniqueConstraint(
                fields=["department", "title"],
                name="uq_designation_department_title",
            )
        ]

    def clean(self) -> None:
        if self.department is None:
            qs = Designation.objects.filter(department__isnull=True, title__iexact=self.title)
            if self.pk:
                qs = qs.exclude(pk=self.pk)
            if qs.exists():
                raise ValidationError({"title": "A designation with this title already exists."})

    def save(self, *args, **kwargs) -> None:
        super().save(*args, **kwargs)
        if not self.code:
            self.code = f"DES{self.pk:03d}"
            super().save(update_fields=["code", "updated_at"])

    def __str__(self) -> str:
        return self.title
