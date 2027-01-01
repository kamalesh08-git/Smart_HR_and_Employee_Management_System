"""Views for leave types, balances, applications, approvals, rejections, and cancellations."""

from decimal import Decimal

from django.db import transaction
from django.db.models import Count, Q
from django.utils import timezone
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.models import User
from apps.audit_logs.models import AuditLog
from apps.audit_logs.services import record_audit_log
from apps.core.permissions import IsAdminOrHRManager
from apps.employees.models import Employee
from apps.leaves.models import LeaveBalance, LeaveRequest, LeaveType
from apps.leaves.serializers import (
    LeaveApproveSerializer,
    LeaveBalanceSerializer,
    LeaveRejectSerializer,
    LeaveRequestSerializer,
    LeaveTypeSerializer,
)
from apps.notifications.models import Notification
from apps.notifications.services import create_notification


def _ensure_employee_balances(employee: Employee, year: int) -> None:
    """Ensure active leave types have initialized balances for the given year."""
    for leave_type in LeaveType.objects.filter(is_active=True):
        LeaveBalance.objects.get_or_create(
            employee=employee,
            leave_type=leave_type,
            year=year,
            defaults={
                "allocated_days": Decimal(leave_type.default_days_per_year),
                "used_days": Decimal("0.00"),
                "remaining_days": Decimal(leave_type.default_days_per_year),
            },
        )


class LeaveTypeViewSet(viewsets.ModelViewSet):
    """Manage leave types (read for all authenticated users, write for HR/Admin)."""

    queryset = LeaveType.objects.all().order_by("name")
    serializer_class = LeaveTypeSerializer

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [IsAuthenticated()]
        return [IsAdminOrHRManager()]

    def get_queryset(self):
        qs = super().get_queryset()
        if not (self.request.user.is_superuser or self.request.user.role in ("ADMIN", "HR_MANAGER")):
            qs = qs.filter(is_active=True)
        return qs


class MyLeaveBalanceView(APIView):
    """Return the authenticated employee's leave balances for the requested or current year."""

    permission_classes = (IsAuthenticated,)

    @extend_schema(summary="Get current employee leave balances", responses={200: LeaveBalanceSerializer(many=True)}, tags=["Leaves"])
    def get(self, request, *args, **kwargs) -> Response:
        employee = Employee.objects.filter(user=request.user).first()
        if not employee:
            return Response([], status=status.HTTP_200_OK)

        year_param = request.query_params.get("year")
        year = int(year_param) if year_param and year_param.isdigit() else timezone.localdate().year
        _ensure_employee_balances(employee, year)
        balances = (
            LeaveBalance.objects.select_related("leave_type", "employee")
            .filter(employee=employee, year=year, leave_type__is_active=True)
            .order_by("leave_type__name")
        )
        return Response(LeaveBalanceSerializer(balances, many=True).data, status=status.HTTP_200_OK)


class LeaveBalanceViewSet(viewsets.ModelViewSet):
    """HR Manager and Admin management of employee leave balances."""

    permission_classes = (IsAdminOrHRManager,)
    queryset = LeaveBalance.objects.select_related("employee", "leave_type").all()
    serializer_class = LeaveBalanceSerializer


class LeaveSummaryView(APIView):
    """Return leave request counts scoped by user role."""

    permission_classes = (IsAuthenticated,)

    @extend_schema(summary="Get leave request counts summary", responses={200: OpenApiTypes.OBJECT}, tags=["Leaves"])
    def get(self, request, *args, **kwargs) -> Response:
        qs = LeaveRequest.objects.all()
        if not (request.user.is_superuser or request.user.role in ("ADMIN", "HR_MANAGER")):
            employee = Employee.objects.filter(user=request.user).first()
            qs = qs.filter(employee=employee) if employee else qs.none()

        agg = qs.aggregate(
            pending=Count("id", filter=Q(status=LeaveRequest.Status.PENDING)),
            approved=Count("id", filter=Q(status=LeaveRequest.Status.APPROVED)),
            rejected=Count("id", filter=Q(status=LeaveRequest.Status.REJECTED)),
            cancelled=Count("id", filter=Q(status=LeaveRequest.Status.CANCELLED)),
            total=Count("id"),
        )
        return Response(agg, status=status.HTTP_200_OK)


class LeaveRequestViewSet(viewsets.ModelViewSet):
    """Leave application, history, approval, rejection, and cancellation API."""

    serializer_class = LeaveRequestSerializer
    queryset = LeaveRequest.objects.none()
    http_method_names = ["get", "post", "head", "options"]

    def get_permissions(self):
        if self.action in ("approve", "reject"):
            return [IsAdminOrHRManager()]
        return [IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user
        qs = LeaveRequest.objects.select_related(
            "employee",
            "employee__department",
            "leave_type",
            "reviewed_by",
        ).order_by("-created_at")

        mine_only = self.request.query_params.get("mine", "").lower() in ("true", "1")
        if mine_only or not (user.is_superuser or user.role in ("ADMIN", "HR_MANAGER")):
            employee = Employee.objects.filter(user=user).first()
            qs = qs.filter(employee=employee) if employee else qs.none()

        status_filter = self.request.query_params.get("status")
        if status_filter and status_filter.lower() != "all":
            qs = qs.filter(status__iexact=status_filter.strip())

        return qs

    def perform_create(self, serializer):
        """Create a leave request and notify active HR and Admin users."""
        employee = Employee.objects.get(user=self.request.user)
        leave_request = serializer.save(employee=employee)

        recipients = User.objects.filter(
            role__in=[User.Role.ADMIN, User.Role.HR_MANAGER],
            is_active=True,
        )

        for recipient in recipients:
            create_notification(
                recipient=recipient,
                title="New Leave Request",
                message=(
                    f"{employee.full_name} ({employee.employee_code}) "
                    f"submitted a {leave_request.leave_type.name} request "
                    f"from {leave_request.start_date} to {leave_request.end_date}."
                ),
                notification_type=Notification.NotificationType.LEAVE,
                reference_type="LeaveRequest",
                reference_id=leave_request.pk,
            )

    @extend_schema(summary="Approve a pending leave request atomically", request=LeaveApproveSerializer, tags=["Leaves"])
    @action(detail=True, methods=["post"], url_path="approve")
    def approve(self, request, pk=None) -> Response:
        serializer = LeaveApproveSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        with transaction.atomic():
            leave_req = (
                LeaveRequest.objects.select_for_update()
                .filter(pk=pk)
                .first()
            )
            if not leave_req:
                return Response(
                    {"success": False, "error": {"code": "not_found", "message": "Leave request not found.", "details": None}},
                    status=status.HTTP_404_NOT_FOUND,
                )
            if leave_req.status != LeaveRequest.Status.PENDING:
                return Response(
                    {
                        "success": False,
                        "error": {
                            "code": "invalid_state",
                            "message": f"Cannot approve a leave request with status '{leave_req.status}'.",
                            "details": None,
                        },
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            balance, _ = LeaveBalance.objects.select_for_update().get_or_create(
                employee=leave_req.employee,
                leave_type=leave_req.leave_type,
                year=leave_req.start_date.year,
                defaults={
                    "allocated_days": Decimal(leave_req.leave_type.default_days_per_year),
                    "used_days": Decimal("0.00"),
                    "remaining_days": Decimal(leave_req.leave_type.default_days_per_year),
                },
            )
            if balance.remaining_days < leave_req.total_days:
                return Response(
                    {
                        "success": False,
                        "error": {
                            "code": "insufficient_balance",
                            "message": "Employee no longer has sufficient leave balance for approval.",
                            "details": None,
                        },
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            balance.used_days += leave_req.total_days
            balance.recalculate_remaining()
            balance.save()

            leave_req.status = LeaveRequest.Status.APPROVED
            leave_req.reviewed_by = request.user
            leave_req.reviewed_at = timezone.now()
            leave_req.review_comment = serializer.validated_data.get("review_comment", "")
            leave_req.save()

            create_notification(
                recipient=leave_req.employee.user,
                title="Leave Request Approved",
                message=(
                    f"Your {leave_req.leave_type.name} request "
                    f"({leave_req.start_date} to {leave_req.end_date}) has been approved."
                ),
                notification_type=Notification.NotificationType.LEAVE,
                reference_type="LeaveRequest",
                reference_id=leave_req.pk,
            )
            record_audit_log(
                actor=request.user,
                action=AuditLog.Action.APPROVE,
                entity_type="LeaveRequest",
                entity_id=leave_req.pk,
                changes={"employee": leave_req.employee.employee_code, "total_days": str(leave_req.total_days)},
                request=request,
            )

        return Response(LeaveRequestSerializer(leave_req).data, status=status.HTTP_200_OK)

    @extend_schema(summary="Reject a pending leave request with required reason", request=LeaveRejectSerializer, tags=["Leaves"])
    @action(detail=True, methods=["post"], url_path="reject")
    def reject(self, request, pk=None) -> Response:
        serializer = LeaveRejectSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        with transaction.atomic():
            leave_req = (
                LeaveRequest.objects.select_for_update()
                .filter(pk=pk)
                .first()
            )
            if not leave_req:
                return Response(
                    {"success": False, "error": {"code": "not_found", "message": "Leave request not found.", "details": None}},
                    status=status.HTTP_404_NOT_FOUND,
                )
            if leave_req.status != LeaveRequest.Status.PENDING:
                return Response(
                    {
                        "success": False,
                        "error": {
                            "code": "invalid_state",
                            "message": f"Cannot reject a leave request with status '{leave_req.status}'.",
                            "details": None,
                        },
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            comment = serializer.validated_data["comment"]
            leave_req.status = LeaveRequest.Status.REJECTED
            leave_req.reviewed_by = request.user
            leave_req.reviewed_at = timezone.now()
            leave_req.review_comment = comment
            leave_req.save()

            create_notification(
                recipient=leave_req.employee.user,
                title="Leave Request Rejected",
                message=(
                    f"Your {leave_req.leave_type.name} request "
                    f"({leave_req.start_date} to {leave_req.end_date}) was rejected: {comment}"
                ),
                notification_type=Notification.NotificationType.LEAVE,
                reference_type="LeaveRequest",
                reference_id=leave_req.pk,
            )
            record_audit_log(
                actor=request.user,
                action=AuditLog.Action.REJECT,
                entity_type="LeaveRequest",
                entity_id=leave_req.pk,
                changes={"employee": leave_req.employee.employee_code, "reason": comment},
                request=request,
            )

        return Response(LeaveRequestSerializer(leave_req).data, status=status.HTTP_200_OK)

    @extend_schema(summary="Cancel a pending leave request", tags=["Leaves"])
    @action(detail=True, methods=["post"], url_path="cancel")
    def cancel(self, request, pk=None) -> Response:
        leave_req = self.get_object()
        is_hr_or_admin = request.user.is_superuser or request.user.role in ("ADMIN", "HR_MANAGER")
        if not is_hr_or_admin and leave_req.employee.user_id != request.user.id:
            return Response(
                {"success": False, "error": {"code": "permission_denied", "message": "You cannot cancel another employee's leave request.", "details": None}},
                status=status.HTTP_403_FORBIDDEN,
            )
        if leave_req.status != LeaveRequest.Status.PENDING:
            return Response(
                {"success": False, "error": {"code": "invalid_state", "message": "Only pending leave requests can be cancelled.", "details": None}},
                status=status.HTTP_400_BAD_REQUEST,
            )
        leave_req.status = LeaveRequest.Status.CANCELLED
        leave_req.save(update_fields=["status", "updated_at"])
        return Response(LeaveRequestSerializer(leave_req).data, status=status.HTTP_200_OK)
