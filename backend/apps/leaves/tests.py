"""Tests for Leave types, balances, applications, overlap checks, and atomic approvals."""

from datetime import timedelta
from decimal import Decimal

import pytest
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.departments.models import Department, Designation
from apps.employees.models import Employee
from apps.leaves.models import LeaveBalance, LeaveType
from apps.notifications.models import Notification


class TestLeaveBalanceUnit:
    """Non-DB unit tests for leave balance calculations."""

    def test_recalculate_remaining(self) -> None:
        bal = LeaveBalance(allocated_days=Decimal("12.00"), used_days=Decimal("3.50"))
        bal.recalculate_remaining()
        assert bal.remaining_days == Decimal("8.50")


@pytest.mark.django_db
class TestLeaveWorkflowAPI:
    """DB integration tests for leave application, overlap, balance deduction, and rejection."""

    def test_leave_apply_overlap_approve_and_reject(self) -> None:
        client = APIClient()
        hr = User.objects.create_user(email="hr@ex.com", password="Password123!", role=User.Role.HR_MANAGER)
        emp_user = User.objects.create_user(email="emp@ex.com", password="Password123!", role=User.Role.EMPLOYEE)
        dept = Department.objects.create(name="IT")
        desig = Designation.objects.create(title="Developer")
        emp = Employee.objects.create(
            user=emp_user,
            first_name="Rahul",
            last_name="Kumar",
            email="emp@ex.com",
            department=dept,
            designation=desig,
        )
        LeaveType.objects.create(name="Casual Leave", default_days_per_year=5)

        today = timezone.localdate()
        start = (today + timedelta(days=2)).isoformat()
        end = (today + timedelta(days=3)).isoformat()

        client.force_authenticate(user=emp_user)
        # Apply 2-day leave
        apply_res = client.post(
            "/api/v1/leaves/requests/",
            {"leave_type": "Casual Leave", "start_date": start, "end_date": end, "reason": "Family trip"},
        )
        assert apply_res.status_code == status.HTTP_201_CREATED
        req_id = apply_res.json()["id"]

        # Overlapping leave fails
        overlap_res = client.post(
            "/api/v1/leaves/requests/",
            {"leave_type": "Casual Leave", "start_date": start, "end_date": end, "reason": "Overlap"},
        )
        assert overlap_res.status_code == status.HTTP_400_BAD_REQUEST

        # Insufficient balance fails (10 days > 5)
        too_long = client.post(
            "/api/v1/leaves/requests/",
            {
                "leave_type": "Casual Leave",
                "start_date": (today + timedelta(days=10)).isoformat(),
                "end_date": (today + timedelta(days=20)).isoformat(),
                "reason": "Long vacation",
            },
        )
        assert too_long.status_code == status.HTTP_400_BAD_REQUEST

        # HR approves atomically -> balance deducted + notification created
        client.force_authenticate(user=hr)
        app_res = client.post(f"/api/v1/leaves/requests/{req_id}/approve/", {})
        assert app_res.status_code == status.HTTP_200_OK
        assert app_res.json()["status"] == "APPROVED"

        bal = LeaveBalance.objects.get(employee=emp, year=(today + timedelta(days=2)).year)
        assert bal.used_days == Decimal("2.00")
        assert bal.remaining_days == Decimal("3.00")
        assert Notification.objects.filter(recipient=emp_user, notification_type="LEAVE").count() == 1
