"""Tests for Attendance check-in, check-out, work hours calculation, and summaries."""

from datetime import datetime, timezone as dt_timezone
from decimal import Decimal

import pytest
from rest_framework import status
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.attendance.models import AttendanceRecord
from apps.departments.models import Department, Designation
from apps.employees.models import Employee


class TestAttendanceWorkHoursUnit:
    """Non-DB unit tests for timezone-aware duration and work hours calculation."""

    def test_compute_work_hours_and_duration_display(self) -> None:
        t_in = datetime(2026, 12, 25, 9, 0, tzinfo=dt_timezone.utc)
        t_out = datetime(2026, 12, 25, 17, 30, tzinfo=dt_timezone.utc)
        rec = AttendanceRecord(check_in_time=t_in, check_out_time=t_out)
        assert rec.compute_work_hours() == Decimal("8.50")
        assert rec.duration_display == "8h 30m"

    def test_in_progress_duration_display(self) -> None:
        t_in = datetime(2026, 12, 25, 9, 0, tzinfo=dt_timezone.utc)
        rec = AttendanceRecord(check_in_time=t_in, check_out_time=None)
        assert rec.duration_display == "In progress"


@pytest.mark.django_db
class TestAttendanceAPI:
    """DB integration tests for check-in, check-out, duplicate guards, and HR summary."""

    def test_check_in_check_out_and_duplicate_guards(self) -> None:
        client = APIClient()
        user = User.objects.create_user(email="rahul@ex.com", password="Password123!", role=User.Role.EMPLOYEE)
        dept = Department.objects.create(name="IT")
        desig = Designation.objects.create(title="Developer")
        Employee.objects.create(
            user=user,
            first_name="Rahul",
            last_name="Kumar",
            email="rahul@ex.com",
            department=dept,
            designation=desig,
        )

        client.force_authenticate(user=user)
        # Check-out before check-in fails
        assert client.post("/api/v1/attendance/check-out/").status_code == status.HTTP_400_BAD_REQUEST

        # Check-in succeeds
        in_res = client.post("/api/v1/attendance/check-in/")
        assert in_res.status_code == status.HTTP_201_CREATED

        # Duplicate check-in fails
        assert client.post("/api/v1/attendance/check-in/").status_code == status.HTTP_400_BAD_REQUEST

        # Check-out succeeds and duplicate check-out fails
        out_res = client.post("/api/v1/attendance/check-out/")
        assert out_res.status_code == status.HTTP_200_OK
        assert client.post("/api/v1/attendance/check-out/").status_code == status.HTTP_400_BAD_REQUEST

        # My records & summary accessible
        assert client.get("/api/v1/attendance/my-records/").json()["count"] == 1
        assert client.get("/api/v1/attendance/summary/").json()["present"] == 1
        assert client.get("/api/v1/attendance/").status_code == status.HTTP_403_FORBIDDEN
