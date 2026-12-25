"""Dashboard analytics and CSV export views tailored for frontend integration."""

import calendar
import csv
from datetime import date, timedelta
from decimal import Decimal
from io import StringIO

from django.db.models import Count, Q, Sum
from django.http import HttpResponse
from django.utils import timezone
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.attendance.models import AttendanceRecord
from apps.audit_logs.models import AuditLog
from apps.audit_logs.services import record_audit_log
from apps.core.negotiation import IgnoreClientContentNegotiation
from apps.core.permissions import IsAdminOrHRManager
from apps.core.utils import sanitize_csv_cell
from apps.departments.models import Department
from apps.employees.models import Employee
from apps.leaves.models import LeaveBalance, LeaveRequest
from apps.payroll.models import PayrollRecord


def _resolve_date_range(params) -> tuple[date, date]:
    """Resolve analytics date window from period or explicit start_date/end_date."""
    today = timezone.localdate()
    start_str = params.get("start_date")
    end_str = params.get("end_date")
    if start_str and end_str:
        try:
            return date.fromisoformat(start_str), date.fromisoformat(end_str)
        except ValueError:
            pass

    period = (params.get("period") or "7d").strip().lower()
    if period in ("90d", "last 90 days", "90"):
        days = 90
    elif period in ("30d", "last 30 days", "30"):
        days = 30
    else:
        days = 7
    return today - timedelta(days=days - 1), today


def _filter_by_department(queryset, dept_param: str | None, field_prefix: str):
    if not dept_param or dept_param.lower() == "all":
        return queryset
    if dept_param.isdigit():
        return queryset.filter(**{f"{field_prefix}id": int(dept_param)})
    return queryset.filter(**{f"{field_prefix}name__iexact": dept_param.strip()})


def _csv_response(filename: str, headers: list[str], rows: list[list[object]]) -> HttpResponse:
    """Build a safe CSV HttpResponse with formula-injection neutralization."""
    buffer = StringIO()
    writer = csv.writer(buffer, lineterminator="\r\n")
    writer.writerow([sanitize_csv_cell(col) for col in headers])
    for row in rows:
        writer.writerow([sanitize_csv_cell(cell) for cell in row])

    response = HttpResponse(buffer.getvalue(), content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    return response


class DashboardAnalyticsView(APIView):
    """Role-scoped dashboard metrics, trends, and summary charts."""

    permission_classes = (IsAuthenticated,)

    @extend_schema(summary="Get role-specific dashboard analytics", responses={200: OpenApiTypes.OBJECT}, tags=["Analytics"])
    def get(self, request, *args, **kwargs) -> Response:
        user = request.user
        today = timezone.localdate()

        if not (user.is_superuser or user.role in ("ADMIN", "HR_MANAGER")):
            employee = Employee.objects.filter(user=user).first()
            if not employee:
                return Response(
                    {
                        "role": user.role,
                        "my_attendance_days": 0,
                        "my_leave_requests": 0,
                        "my_leave_balance": "0.00",
                        "cards": [
                            {"title": "My Attendance", "value": "0 Days", "count": 0},
                            {"title": "My Leave Requests", "value": "0", "count": 0},
                            {"title": "My Leave Balance", "value": "0 Days", "count": 0},
                        ],
                    }
                )

            att_days = AttendanceRecord.objects.filter(
                employee=employee,
                date__year=today.year,
                date__month=today.month,
                status__in=[
                    AttendanceRecord.Status.PRESENT,
                    AttendanceRecord.Status.LATE,
                    AttendanceRecord.Status.HALF_DAY,
                ],
            ).count()
            my_leave_count = LeaveRequest.objects.filter(employee=employee).count()
            balance_total = (
                LeaveBalance.objects.filter(employee=employee, year=today.year).aggregate(
                    total=Sum("remaining_days")
                )["total"]
                or Decimal("0.00")
            )
            return Response(
                {
                    "role": user.role,
                    "my_attendance_days": att_days,
                    "my_leave_requests": my_leave_count,
                    "my_leave_balance": str(balance_total),
                    "cards": [
                        {"title": "My Attendance", "value": f"{att_days} Days", "count": att_days},
                        {"title": "My Leave Requests", "value": str(my_leave_count), "count": my_leave_count},
                        {"title": "My Leave Balance", "value": f"{balance_total:g} Days", "count": float(balance_total)},
                    ],
                }
            )

        dept_param = request.query_params.get("department")
        start_date, end_date = _resolve_date_range(request.query_params)

        emp_qs = _filter_by_department(Employee.objects.all(), dept_param, "department__")
        emp_agg = emp_qs.aggregate(
            total_employees=Count("id"),
            active_employees=Count("id", filter=Q(is_active=True)),
        )
        total_employees = emp_agg["total_employees"]
        active_employees = emp_agg["active_employees"]

        att_today_qs = _filter_by_department(
            AttendanceRecord.objects.filter(date=today),
            dept_param,
            "employee__department__",
        )
        present_today = att_today_qs.filter(
            status__in=[AttendanceRecord.Status.PRESENT, AttendanceRecord.Status.LATE]
        ).count()
        on_leave_today = LeaveRequest.objects.filter(
            status=LeaveRequest.Status.APPROVED,
            start_date__lte=today,
            end_date__gte=today,
        )
        on_leave_today = _filter_by_department(on_leave_today, dept_param, "employee__department__").count()

        leave_qs = _filter_by_department(
            LeaveRequest.objects.filter(start_date__lte=end_date, end_date__gte=start_date),
            dept_param,
            "employee__department__",
        )
        leave_counts = leave_qs.aggregate(
            approved=Count("id", filter=Q(status=LeaveRequest.Status.APPROVED)),
            pending=Count("id", filter=Q(status=LeaveRequest.Status.PENDING)),
            rejected=Count("id", filter=Q(status=LeaveRequest.Status.REJECTED)),
        )
        pending_all = _filter_by_department(
            LeaveRequest.objects.filter(status=LeaveRequest.Status.PENDING),
            dept_param,
            "employee__department__",
        ).count()

        dept_qs = Department.objects.filter(is_active=True)
        if dept_param and dept_param.lower() != "all":
            if dept_param.isdigit():
                dept_qs = dept_qs.filter(pk=int(dept_param))
            else:
                dept_qs = dept_qs.filter(name__iexact=dept_param.strip())

        department_distribution = [
            {
                "department": item.name,
                "employees": item.active_employee_count,
            }
            for item in dept_qs.annotate(
                active_employee_count=Count("employees", filter=Q(employees__is_active=True))
            ).order_by("name")
        ]

        att_range_qs = _filter_by_department(
            AttendanceRecord.objects.filter(date__range=(start_date, end_date)),
            dept_param,
            "employee__department__",
        )
        att_by_day = (
            att_range_qs.values("date")
            .annotate(
                present=Count(
                    "id",
                    filter=Q(status__in=[AttendanceRecord.Status.PRESENT, AttendanceRecord.Status.LATE]),
                ),
                absent=Count("id", filter=Q(status=AttendanceRecord.Status.ABSENT)),
            )
            .order_by("date")
        )
        attendance_trends = [
            {
                "day": row["date"].isoformat(),
                "date": row["date"].isoformat(),
                "present": row["present"],
                "absent": row["absent"],
            }
            for row in att_by_day
        ]

        leave_status_summary = [
            {"status": "Approved", "requests": leave_counts["approved"]},
            {"status": "Pending", "requests": leave_counts["pending"]},
            {"status": "Rejected", "requests": leave_counts["rejected"]},
        ]

        payroll_qs = _filter_by_department(
            PayrollRecord.objects.all(),
            dept_param,
            "employee__department__",
        )
        payroll_by_month = (
            payroll_qs.values("pay_period_year", "pay_period_month")
            .annotate(amount=Sum("net_salary"))
            .order_by("pay_period_year", "pay_period_month")
        )
        monthly_payroll_overview = [
            {
                "month": calendar.month_abbr[row["pay_period_month"]],
                "year": row["pay_period_year"],
                "month_number": row["pay_period_month"],
                "amount": float(row["amount"] or Decimal("0.00")),
            }
            for row in payroll_by_month
        ]

        current_month_payroll = (
            payroll_qs.filter(pay_period_year=today.year, pay_period_month=today.month).aggregate(
                total=Sum("net_salary")
            )["total"]
            or Decimal("0.00")
        )

        return Response(
            {
                "role": user.role,
                "date_range": {"start_date": start_date.isoformat(), "end_date": end_date.isoformat()},
                "total_employees": total_employees,
                "active_employees": active_employees,
                "present_today": present_today,
                "on_leave_today": on_leave_today,
                "pending_leave_requests": pending_all,
                "approved_leave_requests": leave_counts["approved"],
                "rejected_leave_requests": leave_counts["rejected"],
                "monthly_payroll_total": str(current_month_payroll),
                "cards": [
                    {"title": "Total Employees", "value": str(total_employees), "count": total_employees},
                    {"title": "Present Today", "value": str(present_today), "count": present_today},
                    {"title": "On Leave", "value": str(on_leave_today), "count": on_leave_today},
                    {"title": "Pending Leave Requests", "value": str(pending_all), "count": pending_all},
                ],
                "department_distribution": department_distribution,
                "attendance_trends": attendance_trends,
                "leave_status_summary": leave_status_summary,
                "monthly_payroll_overview": monthly_payroll_overview,
            },
            status=status.HTTP_200_OK,
        )


class EmployeeCSVExportView(APIView):
    """Export filtered employee records as CSV (Admin & HR Manager only)."""

    permission_classes = (IsAdminOrHRManager,)
    content_negotiation_class = IgnoreClientContentNegotiation

    @extend_schema(summary="Export employee records CSV", responses={200: OpenApiTypes.BINARY}, tags=["Reports"])
    def get(self, request, *args, **kwargs) -> HttpResponse:
        qs = Employee.objects.select_related("department", "designation").order_by("employee_code")
        qs = _filter_by_department(qs, request.query_params.get("department"), "department__")

        emp_status = request.query_params.get("status")
        if emp_status and emp_status.lower() != "all":
            qs = qs.filter(employment_status__iexact=emp_status.strip())

        rows = [
            [
                emp.employee_code,
                emp.full_name,
                emp.email,
                emp.phone,
                emp.department.name,
                emp.designation.title,
                emp.employment_type,
                emp.employment_status,
                emp.date_of_joining.isoformat() if emp.date_of_joining else "",
            ]
            for emp in qs
        ]
        record_audit_log(
            actor=request.user,
            action=AuditLog.Action.EXPORT,
            entity_type="EmployeeCSV",
            changes={"row_count": len(rows)},
            request=request,
        )
        return _csv_response(
            "employees-report.csv",
            [
                "Employee ID",
                "Full Name",
                "Email",
                "Phone",
                "Department",
                "Designation",
                "Employment Type",
                "Status",
                "Date of Joining",
            ],
            rows,
        )


class AttendanceCSVExportView(APIView):
    """Export filtered attendance records as CSV (Admin & HR Manager only)."""

    permission_classes = (IsAdminOrHRManager,)
    content_negotiation_class = IgnoreClientContentNegotiation

    @extend_schema(summary="Export attendance records CSV", responses={200: OpenApiTypes.BINARY}, tags=["Reports"])
    def get(self, request, *args, **kwargs) -> HttpResponse:
        qs = AttendanceRecord.objects.select_related("employee", "employee__department").order_by("-date")
        params = request.query_params
        qs = _filter_by_department(qs, params.get("department"), "employee__department__")

        if params.get("date"):
            qs = qs.filter(date=params["date"])
        if params.get("start_date") and params.get("end_date"):
            qs = qs.filter(date__range=(params["start_date"], params["end_date"]))
        if params.get("status") and params["status"].lower() != "all":
            qs = qs.filter(status__iexact=params["status"].strip().replace(" ", "_"))

        rows = [
            [
                rec.employee.employee_code,
                rec.employee.full_name,
                rec.employee.department.name,
                rec.date.isoformat(),
                rec.check_in_time.isoformat() if rec.check_in_time else "",
                rec.check_out_time.isoformat() if rec.check_out_time else "",
                str(rec.work_hours),
                rec.get_status_display(),
            ]
            for rec in qs
        ]
        record_audit_log(
            actor=request.user,
            action=AuditLog.Action.EXPORT,
            entity_type="AttendanceCSV",
            changes={"row_count": len(rows)},
            request=request,
        )
        return _csv_response(
            "attendance-report.csv",
            ["Employee ID", "Employee Name", "Department", "Date", "Check In", "Check Out", "Work Hours", "Status"],
            rows,
        )


class LeaveCSVExportView(APIView):
    """Export filtered leave requests as CSV (Admin & HR Manager only)."""

    permission_classes = (IsAdminOrHRManager,)
    content_negotiation_class = IgnoreClientContentNegotiation

    @extend_schema(summary="Export leave records CSV", responses={200: OpenApiTypes.BINARY}, tags=["Reports"])
    def get(self, request, *args, **kwargs) -> HttpResponse:
        qs = LeaveRequest.objects.select_related(
            "employee",
            "employee__department",
            "leave_type",
        ).order_by("-created_at")
        params = request.query_params
        qs = _filter_by_department(qs, params.get("department"), "employee__department__")

        if params.get("status") and params["status"].lower() != "all":
            qs = qs.filter(status__iexact=params["status"].strip())
        if params.get("start_date") and params.get("end_date"):
            qs = qs.filter(start_date__lte=params["end_date"], end_date__gte=params["start_date"])

        rows = [
            [
                req.employee.employee_code,
                req.employee.full_name,
                req.employee.department.name,
                req.leave_type.name,
                req.start_date.isoformat(),
                req.end_date.isoformat(),
                str(req.total_days),
                req.get_status_display(),
                req.reason,
                req.review_comment,
            ]
            for req in qs
        ]
        record_audit_log(
            actor=request.user,
            action=AuditLog.Action.EXPORT,
            entity_type="LeaveCSV",
            changes={"row_count": len(rows)},
            request=request,
        )
        return _csv_response(
            "leave-report.csv",
            [
                "Employee ID",
                "Employee Name",
                "Department",
                "Leave Type",
                "Start Date",
                "End Date",
                "Total Days",
                "Status",
                "Reason",
                "Review Comment",
            ],
            rows,
        )


class PayrollCSVExportView(APIView):
    """Export filtered monthly payroll records as CSV (Admin & HR Manager only)."""

    permission_classes = (IsAdminOrHRManager,)
    content_negotiation_class = IgnoreClientContentNegotiation

    @extend_schema(summary="Export payroll records CSV", responses={200: OpenApiTypes.BINARY}, tags=["Reports"])
    def get(self, request, *args, **kwargs) -> HttpResponse:
        qs = PayrollRecord.objects.select_related(
            "employee",
            "employee__department",
            "salary_structure",
        ).order_by("-pay_period_year", "-pay_period_month", "employee__employee_code")
        params = request.query_params
        qs = _filter_by_department(qs, params.get("department"), "employee__department__")

        if params.get("month") and params["month"].isdigit():
            qs = qs.filter(pay_period_month=int(params["month"]))
        if params.get("year") and params["year"].isdigit():
            qs = qs.filter(pay_period_year=int(params["year"]))
        if params.get("status") and params["status"].lower() != "all":
            qs = qs.filter(payment_status__iexact=params["status"].strip())

        rows = [
            [
                rec.employee.employee_code,
                rec.employee.full_name,
                rec.employee.department.name,
                f"{rec.pay_period_year}-{rec.pay_period_month:02d}",
                str(rec.basic_salary),
                str(rec.allowances),
                str(rec.gross_salary),
                str(rec.total_deductions),
                str(rec.net_salary),
                rec.salary_structure.currency,
                rec.get_payment_status_display(),
            ]
            for rec in qs
        ]
        record_audit_log(
            actor=request.user,
            action=AuditLog.Action.EXPORT,
            entity_type="PayrollCSV",
            changes={"row_count": len(rows)},
            request=request,
        )
        return _csv_response(
            "payroll-report.csv",
            [
                "Employee ID",
                "Employee Name",
                "Department",
                "Period",
                "Basic Salary",
                "Allowances",
                "Gross Salary",
                "Deductions",
                "Net Salary",
                "Currency",
                "Status",
            ],
            rows,
        )


class DepartmentCSVExportView(APIView):
    """Export department employee distribution as CSV (Admin & HR Manager only)."""

    permission_classes = (IsAdminOrHRManager,)
    content_negotiation_class = IgnoreClientContentNegotiation

    @extend_schema(summary="Export department summary CSV", responses={200: OpenApiTypes.BINARY}, tags=["Reports"])
    def get(self, request, *args, **kwargs) -> HttpResponse:
        qs = Department.objects.annotate(
            employee_count=Count("employees", filter=Q(employees__is_active=True))
        ).order_by("name")
        rows = [[dept.code, dept.name, dept.employee_count, "Active" if dept.is_active else "Inactive"] for dept in qs]
        record_audit_log(
            actor=request.user,
            action=AuditLog.Action.EXPORT,
            entity_type="DepartmentCSV",
            changes={"row_count": len(rows)},
            request=request,
        )
        return _csv_response(
            "department-report.csv",
            ["Department Code", "Department Name", "Active Employees", "Status"],
            rows,
        )
