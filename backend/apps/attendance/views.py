"""Views for employee check-in/out, monthly history, summaries, and HR management."""

from decimal import Decimal

from django.db.models import Count, Q, Sum
from django.utils import timezone
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema
from rest_framework import filters, status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.attendance.models import AttendanceRecord
from apps.attendance.serializers import AttendanceNoteSerializer, AttendanceRecordSerializer
from apps.core.permissions import IsAdminOrHRManager
from apps.employees.models import Employee


def _get_request_employee(user) -> Employee | None:
    """Resolve the active Employee profile for an authenticated user."""
    return Employee.objects.select_related("department", "designation").filter(user=user).first()


def _apply_attendance_filters(queryset, params):
    """Apply date, month, year, status, and department query filters."""
    date_val = params.get("date")
    if date_val:
        queryset = queryset.filter(date=date_val)

    month_val = params.get("month")
    if month_val:
        if "-" in month_val:
            year_part, month_part = month_val.split("-", 1)
            if year_part.isdigit() and month_part.isdigit():
                queryset = queryset.filter(date__year=int(year_part), date__month=int(month_part))
        elif month_val.isdigit():
            queryset = queryset.filter(date__month=int(month_val))

    year_val = params.get("year")
    if year_val and year_val.isdigit():
        queryset = queryset.filter(date__year=int(year_val))

    status_val = params.get("status")
    if status_val and status_val.lower() != "all":
        queryset = queryset.filter(status__iexact=status_val.strip().replace(" ", "_"))

    department = params.get("department")
    if department and department.lower() != "all":
        if department.isdigit():
            queryset = queryset.filter(employee__department_id=int(department))
        else:
            queryset = queryset.filter(employee__department__name__iexact=department.strip())

    employee_id = params.get("employee")
    if employee_id and employee_id.isdigit():
        queryset = queryset.filter(employee_id=int(employee_id))

    return queryset


class CheckInView(APIView):
    """Allow an authenticated employee to check in once per calendar day."""

    permission_classes = (IsAuthenticated,)

    @extend_schema(
        summary="Employee daily check-in",
        request=AttendanceNoteSerializer,
        responses={201: AttendanceRecordSerializer},
        tags=["Attendance"],
    )
    def post(self, request, *args, **kwargs) -> Response:
        employee = _get_request_employee(request.user)
        if not employee:
            return Response(
                {
                    "success": False,
                    "error": {
                        "code": "employee_profile_missing",
                        "message": "No employee profile is linked to your user account.",
                        "details": None,
                    },
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = AttendanceNoteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        now = timezone.now()
        today = timezone.localdate(now)

        existing = AttendanceRecord.objects.filter(employee=employee, date=today).first()
        if existing and existing.check_in_time is not None:
            return Response(
                {
                    "success": False,
                    "error": {
                        "code": "duplicate_check_in",
                        "message": "You have already checked in today.",
                        "details": None,
                    },
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        if existing:
            existing.check_in_time = now
            existing.status = AttendanceRecord.Status.PRESENT
            if serializer.validated_data.get("notes"):
                existing.notes = serializer.validated_data["notes"]
            existing.save()
            record = existing
        else:
            record = AttendanceRecord.objects.create(
                employee=employee,
                date=today,
                check_in_time=now,
                status=AttendanceRecord.Status.PRESENT,
                notes=serializer.validated_data.get("notes", ""),
            )

        return Response(AttendanceRecordSerializer(record).data, status=status.HTTP_201_CREATED)


class CheckOutView(APIView):
    """Allow an authenticated employee to check out after checking in today."""

    permission_classes = (IsAuthenticated,)

    @extend_schema(
        summary="Employee daily check-out",
        request=AttendanceNoteSerializer,
        responses={200: AttendanceRecordSerializer},
        tags=["Attendance"],
    )
    def post(self, request, *args, **kwargs) -> Response:
        employee = _get_request_employee(request.user)
        if not employee:
            return Response(
                {
                    "success": False,
                    "error": {
                        "code": "employee_profile_missing",
                        "message": "No employee profile is linked to your user account.",
                        "details": None,
                    },
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = AttendanceNoteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        now = timezone.now()
        today = timezone.localdate(now)

        record = AttendanceRecord.objects.filter(employee=employee, date=today).first()
        if not record or record.check_in_time is None:
            return Response(
                {
                    "success": False,
                    "error": {
                        "code": "invalid_check_out",
                        "message": "Please check in before checking out.",
                        "details": None,
                    },
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        if record.check_out_time is not None:
            return Response(
                {
                    "success": False,
                    "error": {
                        "code": "duplicate_check_out",
                        "message": "You have already checked out today.",
                        "details": None,
                    },
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        if now <= record.check_in_time:
            return Response(
                {
                    "success": False,
                    "error": {
                        "code": "invalid_check_out",
                        "message": "Check-out time must be after check-in time.",
                        "details": None,
                    },
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        record.check_out_time = now
        if serializer.validated_data.get("notes"):
            record.notes = serializer.validated_data["notes"]
        record.save()

        return Response(AttendanceRecordSerializer(record).data, status=status.HTTP_200_OK)


class MyAttendanceViewSet(viewsets.ReadOnlyModelViewSet):
    """List the authenticated employee's own daily and monthly attendance records."""

    permission_classes = (IsAuthenticated,)
    serializer_class = AttendanceRecordSerializer
    queryset = AttendanceRecord.objects.none()

    def get_queryset(self):
        employee = _get_request_employee(self.request.user)
        if not employee:
            return AttendanceRecord.objects.none()
        queryset = (
            AttendanceRecord.objects.select_related("employee", "employee__department")
            .filter(employee=employee)
            .order_by("-date", "-created_at")
        )
        return _apply_attendance_filters(queryset, self.request.query_params)


class AttendanceSummaryView(APIView):
    """Return aggregated attendance counts and work hours scoped by role."""

    permission_classes = (IsAuthenticated,)

    @extend_schema(summary="Get attendance summary statistics", responses={200: OpenApiTypes.OBJECT}, tags=["Attendance"])
    def get(self, request, *args, **kwargs) -> Response:
        queryset = AttendanceRecord.objects.select_related("employee", "employee__department")
        if not (request.user.is_superuser or request.user.role in ("ADMIN", "HR_MANAGER")):
            employee = _get_request_employee(request.user)
            if not employee:
                return Response(
                    {
                        "present": 0,
                        "absent": 0,
                        "half_day": 0,
                        "late": 0,
                        "on_leave": 0,
                        "total_records": 0,
                        "total_work_hours": "0.00",
                    }
                )
            queryset = queryset.filter(employee=employee)

        queryset = _apply_attendance_filters(queryset, request.query_params)
        agg = queryset.aggregate(
            present=Count("id", filter=Q(status=AttendanceRecord.Status.PRESENT)),
            absent=Count("id", filter=Q(status=AttendanceRecord.Status.ABSENT)),
            half_day=Count("id", filter=Q(status=AttendanceRecord.Status.HALF_DAY)),
            late=Count("id", filter=Q(status=AttendanceRecord.Status.LATE)),
            on_leave=Count("id", filter=Q(status=AttendanceRecord.Status.ON_LEAVE)),
            total_records=Count("id"),
            total_work_hours=Sum("work_hours"),
        )
        total_hours = agg["total_work_hours"] or Decimal("0.00")
        return Response(
            {
                "present": agg["present"],
                "absent": agg["absent"],
                "half_day": agg["half_day"],
                "late": agg["late"],
                "on_leave": agg["on_leave"],
                "total_records": agg["total_records"],
                "total_work_hours": str(total_hours),
            }
        )


class AttendanceManagementViewSet(viewsets.ModelViewSet):
    """HR Manager and Administrator attendance management endpoints."""

    permission_classes = (IsAdminOrHRManager,)
    serializer_class = AttendanceRecordSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ["employee__first_name", "employee__last_name", "employee__employee_code"]
    http_method_names = ["get", "post", "patch", "put", "head", "options"]

    def get_queryset(self):
        queryset = AttendanceRecord.objects.select_related(
            "employee",
            "employee__department",
        ).order_by("-date", "-created_at")
        return _apply_attendance_filters(queryset, self.request.query_params)
