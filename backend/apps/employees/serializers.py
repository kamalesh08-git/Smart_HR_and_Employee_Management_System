"""Serializers for employee profile management and frontend compatibility."""

from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from apps.accounts.models import User
from apps.core.utils import split_full_name
from apps.departments.models import Department, Designation
from apps.employees.models import Employee


@extend_schema_field(OpenApiTypes.STR)
class FlexibleDepartmentField(serializers.Field):
    """Accept either a Department primary key or department name."""

    def to_internal_value(self, data) -> Department:
        if isinstance(data, Department):
            return data
        if isinstance(data, int) or (isinstance(data, str) and data.isdigit()):
            dept = Department.objects.filter(pk=int(data)).first()
            if dept:
                return dept
        if isinstance(data, str) and data.strip():
            dept = Department.objects.filter(name__iexact=data.strip()).first()
            if dept:
                return dept
        raise serializers.ValidationError("Department not found.")

    def to_representation(self, value: Department) -> int:
        return value.pk


@extend_schema_field(OpenApiTypes.STR)
class FlexibleDesignationField(serializers.Field):
    """Accept either a Designation primary key or designation title."""

    def to_internal_value(self, data) -> Designation:
        if isinstance(data, Designation):
            return data
        if isinstance(data, int) or (isinstance(data, str) and data.isdigit()):
            desig = Designation.objects.filter(pk=int(data)).first()
            if desig:
                return desig
        if isinstance(data, str) and data.strip():
            desig = Designation.objects.filter(title__iexact=data.strip()).first()
            if desig:
                return desig
        raise serializers.ValidationError("Designation not found.")

    def to_representation(self, value: Designation) -> int:
        return value.pk


class EmployeeSerializer(serializers.ModelSerializer):
    """Serializer for Employee records supporting both ID and label inputs."""

    name = serializers.CharField(required=False, write_only=True)
    full_name = serializers.CharField(required=False, write_only=True)
    first_name = serializers.CharField(required=False)
    department = FlexibleDepartmentField()
    designation = FlexibleDesignationField()
    department_name = serializers.CharField(source="department.name", read_only=True)
    designation_name = serializers.CharField(source="designation.title", read_only=True)
    status = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Employee
        fields = (
            "id",
            "user",
            "employee_code",
            "first_name",
            "last_name",
            "name",
            "full_name",
            "email",
            "phone",
            "department",
            "department_name",
            "designation",
            "designation_name",
            "manager",
            "date_of_birth",
            "date_of_joining",
            "employment_type",
            "employment_status",
            "status",
            "is_active",
            "address",
            "emergency_contact_name",
            "emergency_contact_phone",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")
        extra_kwargs = {
            "employee_code": {"required": False, "allow_blank": True},
            "user": {"required": False, "allow_null": True},
            "last_name": {"required": False, "allow_blank": True},
        }

    def get_status(self, obj: Employee) -> str:
        return "Active" if obj.is_active and obj.employment_status == Employee.EmploymentStatus.ACTIVE else "Inactive"

    def validate_email(self, value: str) -> str:
        normalized = value.strip().lower()
        qs = Employee.objects.filter(email__iexact=normalized)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("This email address is already registered!")
        return normalized

    def validate(self, attrs: dict) -> dict:
        combined_name = attrs.pop("name", None) or attrs.pop("full_name", None)
        if combined_name is not None:
            first_name, last_name = split_full_name(combined_name)
            attrs["first_name"] = first_name
            attrs.setdefault("last_name", last_name)
        elif not self.instance and not attrs.get("first_name"):
            raise serializers.ValidationError({"name": "Employee name is required."})

        manager = attrs.get("manager")
        if self.instance and manager and manager.pk == self.instance.pk:
            raise serializers.ValidationError({"manager": "An employee cannot report to themselves."})

        dob = attrs.get("date_of_birth", self.instance.date_of_birth if self.instance else None)
        doj = attrs.get("date_of_joining", self.instance.date_of_joining if self.instance else None)
        if dob and doj and doj < dob:
            raise serializers.ValidationError(
                {"date_of_joining": "Date of joining cannot precede date of birth."}
            )
        return attrs

    def create(self, validated_data: dict) -> Employee:
        if "user" not in validated_data or validated_data["user"] is None:
            matching_user = User.objects.filter(email__iexact=validated_data["email"]).first()
            if matching_user and not hasattr(matching_user, "employee_profile"):
                validated_data["user"] = matching_user
        return super().create(validated_data)

    def to_representation(self, instance: Employee) -> dict:
        data = super().to_representation(instance)
        data["name"] = instance.full_name
        data["full_name"] = instance.full_name
        return data
