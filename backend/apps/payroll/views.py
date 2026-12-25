"""Views for salary structures, monthly payroll generation, release, and PDF payslips."""

from decimal import Decimal

from django.db import transaction
from django.db.models import Count, Q, Sum
from django.http import HttpResponse
from django.utils import timezone
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema
from rest_framework import filters, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.audit_logs.models import AuditLog
from apps.audit_logs.services import record_audit_log
from apps.core.negotiation import IgnoreClientContentNegotiation
from apps.core.permissions import IsAdminOrHRManager
from apps.employees.models import Employee
from apps.notifications.models import Notification
from apps.notifications.services import create_notification
from apps.payroll.models import PayrollRecord, SalaryStructure
from apps.payroll.pdf import build_payslip_pdf
from apps.payroll.serializers import (
    GeneratePayrollSerializer,
    PayrollRecordSerializer,
    SalaryStructureSerializer,
)


class SalaryStructureViewSet(viewsets.ModelViewSet):
    """Manage employee salary structures (Admin & HR Manager only)."""

    permission_classes = (IsAdminOrHRManager,)
    queryset = SalaryStructure.objects.select_related(
        "employee",
        "employee__department",
        "employee__designation",
    ).all()
    serializer_class = SalaryStructureSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ["employee__first_name", "employee__last_name", "employee__employee_code"]


class PayrollRecordViewSet(viewsets.ReadOnlyModelViewSet):
    """HR/Admin payroll record listing, filtering, finalization, and release."""

    permission_classes = (IsAdminOrHRManager,)
    serializer_class = PayrollRecordSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ["employee__first_name", "employee__last_name", "employee__employee_code"]

    def get_queryset(self):
        qs = PayrollRecord.objects.select_related(
            "employee",
            "employee__department",
            "employee__designation",
            "salary_structure",
        ).all()
        params = self.request.query_params

        month = params.get("month")
        if month and month.isdigit():
            qs = qs.filter(pay_period_month=int(month))

        year = params.get("year")
        if year and year.isdigit():
            qs = qs.filter(pay_period_year=int(year))

        department = params.get("department")
        if department and department.lower() != "all":
            if department.isdigit():
                qs = qs.filter(employee__department_id=int(department))
            else:
                qs = qs.filter(employee__department__name__iexact=department.strip())

        pay_status = params.get("status")
        if pay_status and pay_status.lower() != "all":
            qs = qs.filter(payment_status__iexact=pay_status.strip())

        return qs

    @extend_schema(summary="Get payroll summary totals", tags=["Payroll"])
    @action(detail=False, methods=["get"], url_path="summary")
    def summary(self, request):
        qs = self.get_queryset()
        agg = qs.aggregate(
            total_net_payroll=Sum("net_salary"),
            total_gross_payroll=Sum("gross_salary"),
            draft_count=Count("id", filter=Q(payment_status=PayrollRecord.PaymentStatus.DRAFT)),
            finalized_count=Count("id", filter=Q(payment_status=PayrollRecord.PaymentStatus.FINALIZED)),
            paid_count=Count("id", filter=Q(payment_status=PayrollRecord.PaymentStatus.PAID)),
            total_records=Count("id"),
        )
        return Response(
            {
                "total_net_payroll": str(agg["total_net_payroll"] or Decimal("0.00")),
                "total_gross_payroll": str(agg["total_gross_payroll"] or Decimal("0.00")),
                "draft_count": agg["draft_count"],
                "finalized_count": agg["finalized_count"],
                "paid_count": agg["paid_count"],
                "total_records": agg["total_records"],
            }
        )

    @extend_schema(summary="Finalize a draft payroll record", tags=["Payroll"])
    @action(detail=True, methods=["post"], url_path="finalize")
    def finalize(self, request, pk=None) -> Response:
        record = self.get_object()
        if record.payment_status != PayrollRecord.PaymentStatus.DRAFT:
            return Response(
                {
                    "success": False,
                    "error": {
                        "code": "invalid_state",
                        "message": f"Cannot finalize payroll record in '{record.payment_status}' status.",
                        "details": None,
                    },
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        record.payment_status = PayrollRecord.PaymentStatus.FINALIZED
        record.save(update_fields=["payment_status", "updated_at"])
        record_audit_log(
            actor=request.user,
            action=AuditLog.Action.PAYROLL_FINALIZE,
            entity_type="PayrollRecord",
            entity_id=record.pk,
            changes={"employee": record.employee.employee_code, "net_salary": str(record.net_salary)},
            request=request,
        )
        return Response(PayrollRecordSerializer(record).data, status=status.HTTP_200_OK)

    @extend_schema(summary="Release/mark payroll record as paid and notify employee", tags=["Payroll"])
    @action(detail=True, methods=["post"], url_path="release")
    def release(self, request, pk=None) -> Response:
        with transaction.atomic():
            record = (
                PayrollRecord.objects.select_for_update()
                .filter(pk=pk)
                .first()
            )
            if not record:
                return Response(
                    {"success": False, "error": {"code": "not_found", "message": "Payroll record not found.", "details": None}},
                    status=status.HTTP_404_NOT_FOUND,
                )
            if record.payment_status == PayrollRecord.PaymentStatus.PAID:
                return Response(
                    {"success": False, "error": {"code": "already_paid", "message": "Payroll record is already marked as Paid.", "details": None}},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            record.payment_status = PayrollRecord.PaymentStatus.PAID
            record.paid_at = timezone.now()
            record.save(update_fields=["payment_status", "paid_at", "updated_at"])

            create_notification(
                recipient=record.employee.user,
                title="Payslip Released",
                message=(
                    f"Your payroll for {record.pay_period_month:02d}/{record.pay_period_year} "
                    f"(Net: {record.salary_structure.currency} {record.net_salary}) has been released."
                ),
                notification_type=Notification.NotificationType.PAYROLL,
                reference_type="PayrollRecord",
                reference_id=record.pk,
            )
            record_audit_log(
                actor=request.user,
                action=AuditLog.Action.PAYROLL_RELEASE,
                entity_type="PayrollRecord",
                entity_id=record.pk,
                changes={"employee": record.employee.employee_code, "net_salary": str(record.net_salary)},
                request=request,
            )
        return Response(PayrollRecordSerializer(record).data, status=status.HTTP_200_OK)


class GeneratePayrollView(APIView):
    """Generate monthly payroll records while preventing duplicate period runs."""

    permission_classes = (IsAdminOrHRManager,)

    @extend_schema(summary="Generate monthly payroll records", request=GeneratePayrollSerializer, responses={201: OpenApiTypes.OBJECT}, tags=["Payroll"])
    def post(self, request, *args, **kwargs) -> Response:
        serializer = GeneratePayrollSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        month = serializer.validated_data["month"]
        year = serializer.validated_data["year"]
        working_days = serializer.validated_data["working_days"]
        department = serializer.validated_data.get("department", "").strip()
        employee_ids = serializer.validated_data.get("employee_ids")

        structures = SalaryStructure.objects.select_related(
            "employee",
            "employee__department",
        ).filter(is_active=True, employee__is_active=True)

        if department and department.lower() != "all":
            if department.isdigit():
                structures = structures.filter(employee__department_id=int(department))
            else:
                structures = structures.filter(employee__department__name__iexact=department)

        if employee_ids:
            structures = structures.filter(employee_id__in=employee_ids)

        existing_emp_ids = set(
            PayrollRecord.objects.filter(
                pay_period_month=month,
                pay_period_year=year,
            ).values_list("employee_id", flat=True)
        )

        created_records = []
        skipped_employees = []
        with transaction.atomic():
            for structure in structures:
                if structure.employee_id in existing_emp_ids:
                    skipped_employees.append(structure.employee.employee_code)
                    continue
                basic = Decimal(structure.basic_salary)
                allowances = Decimal(structure.allowances)
                deductions = Decimal(structure.deductions)
                gross = basic + allowances
                net = max(Decimal("0.00"), gross - deductions)
                record = PayrollRecord.objects.create(
                    employee=structure.employee,
                    salary_structure=structure,
                    pay_period_month=month,
                    pay_period_year=year,
                    working_days=working_days,
                    payable_days=Decimal(working_days),
                    basic_salary=basic,
                    allowances=allowances,
                    gross_salary=gross,
                    total_deductions=deductions,
                    net_salary=net,
                    payment_status=PayrollRecord.PaymentStatus.DRAFT,
                    generated_by=request.user,
                )
                created_records.append(record)

            if created_records:
                record_audit_log(
                    actor=request.user,
                    action=AuditLog.Action.PAYROLL_GENERATE,
                    entity_type="PayrollRecord",
                    entity_id=f"{year}-{month:02d}",
                    changes={"created_count": len(created_records), "skipped_count": len(skipped_employees)},
                    request=request,
                )

        if not created_records and skipped_employees:
            return Response(
                {
                    "success": False,
                    "error": {
                        "code": "duplicate_payroll",
                        "message": f"Payroll for {month:02d}/{year} has already been generated for all matching employees.",
                        "details": {"skipped_employees": skipped_employees},
                    },
                },
                status=status.HTTP_409_CONFLICT,
            )

        return Response(
            {
                "created_count": len(created_records),
                "skipped_count": len(skipped_employees),
                "skipped_employees": skipped_employees,
                "records": PayrollRecordSerializer(created_records, many=True).data,
            },
            status=status.HTTP_201_CREATED,
        )


class MySalaryView(APIView):
    """Return the authenticated employee's own salary structure and latest payroll record."""

    permission_classes = (IsAuthenticated,)

    @extend_schema(summary="Get current employee salary structure", responses={200: SalaryStructureSerializer}, tags=["Payroll"])
    def get(self, request, *args, **kwargs) -> Response:
        employee = Employee.objects.select_related("department", "designation").filter(user=request.user).first()
        if not employee:
            return Response(
                {"success": False, "error": {"code": "not_found", "message": "Employee profile not found.", "details": None}},
                status=status.HTTP_404_NOT_FOUND,
            )
        structure = SalaryStructure.objects.filter(employee=employee, is_active=True).first()
        if not structure:
            return Response(
                {"success": False, "error": {"code": "not_found", "message": "Salary structure not configured.", "details": None}},
                status=status.HTTP_404_NOT_FOUND,
            )
        latest_record = (
            PayrollRecord.objects.filter(
                employee=employee,
                payment_status__in=[PayrollRecord.PaymentStatus.FINALIZED, PayrollRecord.PaymentStatus.PAID],
            )
            .order_by("-pay_period_year", "-pay_period_month")
            .first()
        )
        data = SalaryStructureSerializer(structure).data
        data["latest_payroll"] = PayrollRecordSerializer(latest_record).data if latest_record else None
        return Response(data, status=status.HTTP_200_OK)


class MyPayslipsView(APIView):
    """List finalized/paid payslips belonging strictly to the authenticated employee."""

    permission_classes = (IsAuthenticated,)

    @extend_schema(summary="List current employee payslips", responses={200: PayrollRecordSerializer(many=True)}, tags=["Payroll"])
    def get(self, request, *args, **kwargs) -> Response:
        employee = Employee.objects.filter(user=request.user).first()
        if not employee:
            return Response([], status=status.HTTP_200_OK)
        records = PayrollRecord.objects.select_related(
            "employee",
            "employee__department",
            "employee__designation",
            "salary_structure",
        ).filter(
            employee=employee,
            payment_status__in=[PayrollRecord.PaymentStatus.FINALIZED, PayrollRecord.PaymentStatus.PAID],
        )
        return Response(PayrollRecordSerializer(records, many=True).data, status=status.HTTP_200_OK)


class PayslipPDFDownloadView(APIView):
    """Download a PDF payslip for a finalized/paid payroll record with strict ownership check."""

    permission_classes = (IsAuthenticated,)
    content_negotiation_class = IgnoreClientContentNegotiation

    @extend_schema(summary="Download PDF payslip", responses={200: OpenApiTypes.BINARY}, tags=["Payroll"])
    def get(self, request, pk: int, *args, **kwargs) -> HttpResponse | Response:
        record = (
            PayrollRecord.objects.select_related(
                "employee",
                "employee__user",
                "employee__department",
                "employee__designation",
                "salary_structure",
            )
            .filter(pk=pk)
            .first()
        )
        if not record:
            return Response(
                {"success": False, "error": {"code": "not_found", "message": "Payslip not found.", "details": None}},
                status=status.HTTP_404_NOT_FOUND,
            )

        is_hr_or_admin = request.user.is_superuser or request.user.role in ("ADMIN", "HR_MANAGER")
        is_owner = record.employee.user_id == request.user.id
        if not (is_hr_or_admin or is_owner):
            return Response(
                {"success": False, "error": {"code": "permission_denied", "message": "You do not have permission to access this payslip.", "details": None}},
                status=status.HTTP_403_FORBIDDEN,
            )

        if not is_hr_or_admin and record.payment_status == PayrollRecord.PaymentStatus.DRAFT:
            return Response(
                {"success": False, "error": {"code": "not_released", "message": "Draft payslips are not available for download.", "details": None}},
                status=status.HTTP_403_FORBIDDEN,
            )

        pdf_bytes = build_payslip_pdf(record)
        filename = f"payslip-{record.employee.employee_code}-{record.pay_period_year}-{record.pay_period_month:02d}.pdf"
        response = HttpResponse(pdf_bytes, content_type="application/pdf")
        response["Content-Disposition"] = f'attachment; filename="{filename}"'
        return response
