"""Tests for Payroll calculations, duplicate run prevention, RBAC, and PDF payslips."""

from decimal import Decimal

import pytest
from rest_framework import status
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.departments.models import Department, Designation
from apps.employees.models import Employee
from apps.notifications.models import Notification
from apps.payroll.models import PayrollRecord, SalaryStructure
from apps.payroll.pdf import build_payslip_pdf


class TestPayrollDecimalAndPDFUnit:
    """Non-DB unit tests for Decimal salary calculations and ReportLab PDF generation."""

    def test_salary_structure_decimal_math(self) -> None:
        emp = Employee(employee_code="EMP001", first_name="Rahul", last_name="Kumar")
        struct = SalaryStructure(
            employee=emp,
            basic_salary=Decimal("30000.00"),
            allowances=Decimal("5000.00"),
            deductions=Decimal("2000.00"),
        )
        assert struct.gross_salary == Decimal("35000.00")
        assert struct.net_salary == Decimal("33000.00")

    def test_build_payslip_pdf_outputs_valid_pdf_bytes(self) -> None:
        dept = Department(name="IT")
        desig = Designation(title="Software Developer")
        emp = Employee(
            employee_code="EMP001",
            first_name="Rahul",
            last_name="Kumar",
            department=dept,
            designation=desig,
        )
        struct = SalaryStructure(
            employee=emp,
            basic_salary=Decimal("30000.00"),
            allowances=Decimal("5000.00"),
            deductions=Decimal("2000.00"),
            currency="INR",
        )
        rec = PayrollRecord(
            employee=emp,
            salary_structure=struct,
            pay_period_month=12,
            pay_period_year=2026,
            working_days=22,
            payable_days=Decimal("22.00"),
            basic_salary=Decimal("30000.00"),
            allowances=Decimal("5000.00"),
            gross_salary=Decimal("35000.00"),
            total_deductions=Decimal("2000.00"),
            net_salary=Decimal("33000.00"),
            payment_status=PayrollRecord.PaymentStatus.PAID,
        )
        pdf_bytes = build_payslip_pdf(rec)
        assert pdf_bytes.startswith(b"%PDF")
        assert len(pdf_bytes) > 500


@pytest.mark.django_db
class TestPayrollAPI:
    """DB integration tests for payroll generation, duplicate prevention, release, and PDF access."""

    def test_payroll_generation_duplicate_prevention_release_and_rbac(self) -> None:
        client = APIClient()
        hr = User.objects.create_user(email="hr@ex.com", password="Password123!", role=User.Role.HR_MANAGER)
        emp1_user = User.objects.create_user(email="e1@ex.com", password="Password123!", role=User.Role.EMPLOYEE)
        emp2_user = User.objects.create_user(email="e2@ex.com", password="Password123!", role=User.Role.EMPLOYEE)
        dept = Department.objects.create(name="IT")
        desig = Designation.objects.create(title="Developer")
        emp1 = Employee.objects.create(
            user=emp1_user, first_name="Rahul", last_name="K", email="e1@ex.com", department=dept, designation=desig
        )
        SalaryStructure.objects.create(
            employee=emp1, basic_salary=Decimal("30000.00"), allowances=Decimal("5000.00"), deductions=Decimal("2000.00")
        )

        client.force_authenticate(user=hr)
        gen_res = client.post("/api/v1/payroll/generate/", {"month": 12, "year": 2026})
        assert gen_res.status_code == status.HTTP_201_CREATED
        rec_id = gen_res.json()["records"][0]["id"]

        # Duplicate payroll run for same period returns 409 Conflict
        dup_res = client.post("/api/v1/payroll/generate/", {"month": 12, "year": 2026})
        assert dup_res.status_code == status.HTTP_409_CONFLICT

        # Finalize and release
        assert client.post(f"/api/v1/payroll/records/{rec_id}/finalize/").status_code == status.HTTP_200_OK
        rel_res = client.post(f"/api/v1/payroll/records/{rec_id}/release/")
        assert rel_res.status_code == status.HTTP_200_OK
        assert rel_res.json()["payment_status"] == "PAID"
        assert Notification.objects.filter(recipient=emp1_user, notification_type="PAYROLL").count() == 1

        # Owner can download PDF (even with explicit Accept: application/pdf), other employee is forbidden
        client.force_authenticate(user=emp1_user)
        pdf_res = client.get(f"/api/v1/payroll/my-payslips/{rec_id}/pdf/", HTTP_ACCEPT="application/pdf")
        assert pdf_res.status_code == status.HTTP_200_OK
        assert pdf_res["Content-Type"] == "application/pdf"
        assert pdf_res.content.startswith(b"%PDF")

        client.force_authenticate(user=emp2_user)
        assert client.get(f"/api/v1/payroll/my-payslips/{rec_id}/pdf/").status_code == status.HTTP_403_FORBIDDEN
