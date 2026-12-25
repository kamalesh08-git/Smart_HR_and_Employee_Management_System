"""Tests for Departments and Designations APIs."""

import pytest
from rest_framework import status
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.departments.models import Department, Designation


class TestDepartmentModelSchema:
    """Non-DB verification of Department and Designation models."""

    def test_model_fields_exist(self) -> None:
        dept_fields = {f.name for f in Department._meta.get_fields()}
        desig_fields = {f.name for f in Designation._meta.get_fields()}
        assert {"name", "code", "is_active", "created_at", "updated_at"}.issubset(dept_fields)
        assert {"title", "code", "department", "is_active", "created_at", "updated_at"}.issubset(desig_fields)


@pytest.mark.django_db
class TestDepartmentAndDesignationAPI:
    """DB integration tests for department and designation CRUD and RBAC."""

    def test_hr_can_create_and_employee_cannot_create_department(self) -> None:
        client = APIClient()
        emp = User.objects.create_user(email="emp@ex.com", password="Password123!", role=User.Role.EMPLOYEE)
        hr = User.objects.create_user(email="hr@ex.com", password="Password123!", role=User.Role.HR_MANAGER)

        client.force_authenticate(user=emp)
        assert client.post("/api/v1/departments/", {"name": "IT"}).status_code == status.HTTP_403_FORBIDDEN

        client.force_authenticate(user=hr)
        res = client.post("/api/v1/departments/", {"name": "IT"})
        assert res.status_code == status.HTTP_201_CREATED
        assert res.json()["code"] == f"DEPT{res.json()['id']:03d}"

        desig_res = client.post("/api/v1/designations/", {"name": "Developer"})
        assert desig_res.status_code == status.HTTP_201_CREATED
        assert desig_res.json()["name"] == "Developer"
        assert desig_res.json()["code"] == f"DES{desig_res.json()['id']:03d}"
