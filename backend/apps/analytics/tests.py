"""Tests for Dashboard Analytics and CSV Export endpoints including formula injection safety."""

from decimal import Decimal

import pytest
from rest_framework import status
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.core.utils import sanitize_csv_cell
from apps.departments.models import Department, Designation
from apps.employees.models import Employee
from apps.payroll.models import SalaryStructure


class TestCSVFormulaSanitizationUnit:
    """Non-DB unit tests verifying spreadsheet formula-injection neutralization."""

    def test_sanitize_csv_cell_prefixes_dangerous_formulas(self) -> None:
        assert sanitize_csv_cell("=SUM(A1:A2)") == "'=SUM(A1:A2)"
        assert sanitize_csv_cell("+cmd|' /C calc'!A0") == "'+cmd|' /C calc'!A0"
        assert sanitize_csv_cell("-2+3") == "'-2+3"
        assert sanitize_csv_cell("@SUM(1,2)") == "'@SUM(1,2)"
        assert sanitize_csv_cell("  =1+1") == "'  =1+1"
        assert sanitize_csv_cell("Rahul Kumar") == "Rahul Kumar"


@pytest.mark.django_db
class TestAnalyticsAndCSVExportsAPI:
    """DB integration tests for role-scoped analytics and secure CSV exports."""

    def test_dashboard_and_csv_exports_respect_rbac_and_sanitize_formulas(self) -> None:
        client = APIClient()
        hr = User.objects.create_user(email="hr@ex.com", password="Password123!", role=User.Role.HR_MANAGER)
        emp_user = User.objects.create_user(email="emp@ex.com", password="Password123!", role=User.Role.EMPLOYEE)
        dept = Department.objects.create(name="IT")
        desig = Designation.objects.create(title="Developer")
        emp = Employee.objects.create(
            user=emp_user,
            first_name="=CMD()",
            last_name="Test",
            email="emp@ex.com",
            department=dept,
            designation=desig,
        )
        SalaryStructure.objects.create(
            employee=emp, basic_salary=Decimal("30000.00"), allowances=Decimal("5000.00"), deductions=Decimal("2000.00")
        )

        # Employee gets scoped employee dashboard and is blocked from CSV exports
        client.force_authenticate(user=emp_user)
        emp_dash = client.get("/api/v1/analytics/dashboard/")
        assert emp_dash.status_code == status.HTTP_200_OK
        assert emp_dash.json()["role"] == "EMPLOYEE"
        assert client.get("/api/v1/reports/employees/csv/").status_code == status.HTTP_403_FORBIDDEN
        assert client.get("/api/v1/reports/payroll/csv/").status_code == status.HTTP_403_FORBIDDEN

        # HR Manager gets full dashboard analytics and sanitized CSV exports
        client.force_authenticate(user=hr)
        hr_dash = client.get("/api/v1/analytics/dashboard/?period=30d&department=IT")
        assert hr_dash.status_code == status.HTTP_200_OK
        assert hr_dash.json()["total_employees"] == 1
        assert "department_distribution" in hr_dash.json()
        assert "attendance_trends" in hr_dash.json()
        assert "leave_status_summary" in hr_dash.json()
        assert "monthly_payroll_overview" in hr_dash.json()

        for path in (
            "/api/v1/reports/employees/csv/",
            "/api/v1/reports/attendance/csv/",
            "/api/v1/reports/leaves/csv/",
            "/api/v1/reports/payroll/csv/",
            "/api/v1/reports/departments/csv/",
        ):
            csv_res = client.get(path, HTTP_ACCEPT="text/csv")
            assert csv_res.status_code == status.HTTP_200_OK
            assert csv_res["Content-Type"].startswith("text/csv")
            assert "attachment;" in csv_res["Content-Disposition"]

        emp_csv = client.get("/api/v1/reports/employees/csv/").content.decode("utf-8")
        assert "'=CMD() Test" in emp_csv
