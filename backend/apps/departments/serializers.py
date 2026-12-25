"""Serializers for departments and designations."""

from rest_framework import serializers

from apps.departments.models import Department, Designation


class DepartmentSerializer(serializers.ModelSerializer):
    """Serializer for Department CRUD operations."""

    employee_count = serializers.IntegerField(source="employees.count", read_only=True)

    class Meta:
        model = Department
        fields = (
            "id",
            "code",
            "name",
            "description",
            "manager",
            "is_active",
            "employee_count",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")
        validators = []
        extra_kwargs = {
            "code": {"required": False, "allow_blank": True},
        }

    def validate_name(self, value: str) -> str:
        cleaned = value.strip()
        qs = Department.objects.filter(name__iexact=cleaned)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("This department already exists.")
        return cleaned


class DesignationSerializer(serializers.ModelSerializer):
    """Serializer for Designation CRUD operations accepting title or name."""

    name = serializers.CharField(required=False, write_only=True)
    title = serializers.CharField(required=False)
    department_name = serializers.CharField(source="department.name", read_only=True, default=None)

    class Meta:
        model = Designation
        fields = (
            "id",
            "code",
            "title",
            "name",
            "department",
            "department_name",
            "level",
            "description",
            "is_active",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")
        validators = []
        extra_kwargs = {
            "code": {"required": False, "allow_blank": True},
            "department": {"required": False, "allow_null": True},
        }

    def validate(self, attrs: dict) -> dict:
        title = attrs.get("title") or attrs.pop("name", None)
        if not title and self.instance:
            title = self.instance.title
        if not title or not title.strip():
            raise serializers.ValidationError({"title": "Designation title is required."})

        cleaned_title = title.strip()
        attrs["title"] = cleaned_title
        department = attrs.get("department", self.instance.department if self.instance else None)

        qs = Designation.objects.filter(department=department, title__iexact=cleaned_title)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError({"title": "This designation already exists."})
        return attrs

    def to_representation(self, instance: Designation) -> dict:
        data = super().to_representation(instance)
        data["name"] = instance.title
        return data
