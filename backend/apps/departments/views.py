"""Views for Department and Designation management."""

from django.db.models import ProtectedError
from rest_framework import filters, status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.core.permissions import IsAdminOrHRManager
from apps.departments.models import Department, Designation
from apps.departments.serializers import DepartmentSerializer, DesignationSerializer


class DepartmentViewSet(viewsets.ModelViewSet):
    """CRUD API for organizational departments."""

    queryset = Department.objects.all().order_by("name")
    serializer_class = DepartmentSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ["name", "code"]

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [IsAuthenticated()]
        return [IsAdminOrHRManager()]

    def destroy(self, request, *args, **kwargs) -> Response:
        instance = self.get_object()
        try:
            self.perform_destroy(instance)
        except ProtectedError:
            return Response(
                {
                    "success": False,
                    "error": {
                        "code": "conflict",
                        "message": "Cannot delete a department that has assigned employees or designations.",
                        "details": None,
                    },
                },
                status=status.HTTP_409_CONFLICT,
            )
        return Response(status=status.HTTP_204_NO_CONTENT)


class DesignationViewSet(viewsets.ModelViewSet):
    """CRUD API for job designations."""

    queryset = Designation.objects.select_related("department").all().order_by("title")
    serializer_class = DesignationSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ["title", "code", "level"]

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [IsAuthenticated()]
        return [IsAdminOrHRManager()]

    def get_queryset(self):
        queryset = super().get_queryset()
        department_id = self.request.query_params.get("department")
        if department_id:
            queryset = queryset.filter(department_id=department_id)
        return queryset

    def destroy(self, request, *args, **kwargs) -> Response:
        instance = self.get_object()
        try:
            self.perform_destroy(instance)
        except ProtectedError:
            return Response(
                {
                    "success": False,
                    "error": {
                        "code": "conflict",
                        "message": "Cannot delete a designation assigned to existing employees.",
                        "details": None,
                    },
                },
                status=status.HTTP_409_CONFLICT,
            )
        return Response(status=status.HTTP_204_NO_CONTENT)
