"""Views for Employee directory, profile retrieval, and safe deactivation."""

from django.db.models import Q
from drf_spectacular.utils import extend_schema
from rest_framework import filters, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.audit_logs.models import AuditLog
from apps.audit_logs.services import record_audit_log
from apps.core.permissions import IsAdminOrHRManager, IsOwnerOrAdminOrHRManager
from apps.employees.models import Employee
from apps.employees.serializers import EmployeeSerializer


class EmployeeViewSet(viewsets.ModelViewSet):
    """Employee management API (disables hard DELETE to protect historical HR records)."""

    queryset = Employee.objects.select_related("department", "designation", "user", "manager").all()
    serializer_class = EmployeeSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ["first_name", "last_name", "email", "employee_code", "department__name", "designation__title"]
    http_method_names = ["get", "post", "patch", "put", "head", "options"]

    def get_permissions(self):
        if self.action == "me":
            return [IsAuthenticated()]
        if self.action == "retrieve":
            return [IsOwnerOrAdminOrHRManager()]
        return [IsAdminOrHRManager()]

    def get_queryset(self):
        queryset = super().get_queryset()
        params = self.request.query_params

        department = params.get("department")
        if department and department.lower() != "all":
            if department.isdigit():
                queryset = queryset.filter(department_id=int(department))
            else:
                queryset = queryset.filter(department__name__iexact=department.strip())

        emp_status = params.get("status")
        if emp_status and emp_status.lower() != "all":
            normalized = emp_status.strip().upper()
            if normalized == "ACTIVE":
                queryset = queryset.filter(is_active=True, employment_status=Employee.EmploymentStatus.ACTIVE)
            elif normalized == "INACTIVE":
                queryset = queryset.filter(Q(is_active=False) | Q(employment_status=Employee.EmploymentStatus.INACTIVE))
            else:
                queryset = queryset.filter(employment_status=normalized)

        is_active = params.get("is_active")
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() in ("true", "1", "yes"))

        return queryset

    @extend_schema(summary="Get current authenticated user's employee profile", tags=["Employees"])
    @action(detail=False, methods=["get"], url_path="me")
    def me(self, request):
        employee = (
            Employee.objects.select_related("department", "designation", "user", "manager")
            .filter(user=request.user)
            .first()
        )
        if not employee:
            return Response(
                {
                    "success": False,
                    "error": {
                        "code": "not_found",
                        "message": "Employee profile not found for the current user.",
                        "details": None,
                    },
                },
                status=status.HTTP_404_NOT_FOUND,
            )
        return Response(EmployeeSerializer(employee).data, status=status.HTTP_200_OK)

    @extend_schema(summary="Deactivate an employee without deleting historical records", tags=["Employees"])
    @action(detail=True, methods=["post"], url_path="deactivate")
    def deactivate(self, request, pk=None):
        employee = self.get_object()
        employee.is_active = False
        employee.employment_status = Employee.EmploymentStatus.INACTIVE
        employee.save(update_fields=["is_active", "employment_status", "updated_at"])

        if employee.user and employee.user.is_active:
            employee.user.is_active = False
            employee.user.save(update_fields=["is_active", "updated_at"])

        record_audit_log(
            actor=request.user,
            action=AuditLog.Action.DEACTIVATE,
            entity_type="Employee",
            entity_id=employee.pk,
            changes={"employee_code": employee.employee_code},
            request=request,
        )
        return Response(EmployeeSerializer(employee).data, status=status.HTTP_200_OK)
