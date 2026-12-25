"""Tests for Employee directory, filtering, pagination, and soft deactivation."""

import pytest
from rest_framework import status
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.departments.models import Department, Designation
from apps.employees.models import Employee


class TestEmployeeModelSchema:
    """Non-DB verification of Employee model structure and properties."""

    def test_employee_full_name_and_fields(self) -> None:
        emp = Employee(first_name="Rahul", last_name="Kumar", email="rahul@example.com")
        assert emp.full_name == "Rahul Kumar"
        field_names = {f.name for f in Employee._meta.get_fields()}
        assert {"employee_code", "department", "designation", "is_active", "employment_status"}.issubset(field_names)


@pytest.mark.django_db
class TestEmployeeAPI:
    """DB integration tests for Employee CRUD, RBAC, and deactivation."""

    def test_employee_lifecycle_and_rbac(self) -> None:
        client = APIClient()
        hr = User.objects.create_user(email="hr@ex.com", password="Password123!", role=User.Role.HR_MANAGER)
        emp_user = User.objects.create_user(email="rahul@ex.com", password="Password123!", role=User.Role.EMPLOYEE)
        other_user = User.objects.create_user(email="other@ex.com", password="Password123!", role=User.Role.EMPLOYEE)
        Department.objects.create(name="IT")
        Designation.objects.create(title="Developer")

        client.force_authenticate(user=hr)
        create_res = client.post(
            "/api/v1/employees/",
            {
                "name": "Rahul Kumar",
                "email": "rahul@ex.com",
                "department": "IT",
                "designation": "Developer",
            },
        )
        assert create_res.status_code == status.HTTP_201_CREATED
        emp_id = create_res.json()["id"]
        assert create_res.json()["employee_code"] == f"EMP{emp_id:03d}"
        assert create_res.json()["status"] == "Active"

        # Self can access /me/ and own detail, other employee cannot
        client.force_authenticate(user=emp_user)
        assert client.get("/api/v1/employees/me/").status_code == status.HTTP_200_OK
        assert client.get("/api/v1/employees/").status_code == status.HTTP_403_FORBIDDEN

        client.force_authenticate(user=other_user)
        assert client.get(f"/api/v1/employees/{emp_id}/").status_code == status.HTTP_403_FORBIDDEN

        # HR cannot hard-delete, only deactivate
        client.force_authenticate(user=hr)
        assert client.delete(f"/api/v1/employees/{emp_id}/").status_code == status.HTTP_405_METHOD_NOT_ALLOWED

        deact_res = client.post(f"/api/v1/employees/{emp_id}/deactivate/")
        assert deact_res.status_code == status.HTTP_200_OK
        assert deact_res.json()["is_active"] is False
        assert deact_res.json()["status"] == "Inactive"
