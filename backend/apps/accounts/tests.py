"""Unit and database integration tests for custom User, JWT auth, RBAC, and profile endpoints."""

import pytest
from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import IntegrityError
from rest_framework import status
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.accounts.serializers import normalize_role_value


class TestCustomUserModel:
    """Verify AUTH_USER_MODEL, roles, fields, and manager validation."""

    def test_auth_user_model_is_configured(self) -> None:
        assert settings.AUTH_USER_MODEL == "accounts.User"
        assert get_user_model() is User

    def test_supported_roles_defined(self) -> None:
        assert User.Role.ADMIN == "ADMIN"
        assert User.Role.HR_MANAGER == "HR_MANAGER"
        assert User.Role.EMPLOYEE == "EMPLOYEE"

    def test_role_normalization_supports_frontend_labels(self) -> None:
        assert normalize_role_value("Admin") == User.Role.ADMIN
        assert normalize_role_value("HR Manager") == User.Role.HR_MANAGER
        assert normalize_role_value("Employee") == User.Role.EMPLOYEE
        assert normalize_role_value("HR_MANAGER") == User.Role.HR_MANAGER

    def test_username_field_and_timestamps(self) -> None:
        assert User.USERNAME_FIELD == "email"
        assert User.REQUIRED_FIELDS == ["first_name", "last_name"]
        field_names = {f.name for f in User._meta.get_fields()}
        assert {"email", "phone", "role", "created_at", "updated_at"}.issubset(field_names)

    def test_user_string_and_full_name(self) -> None:
        user = User(
            email="kamalesh@example.com",
            first_name="Kamalesh",
            last_name="S",
            role=User.Role.ADMIN,
        )
        assert str(user) == "kamalesh@example.com (ADMIN)"
        assert user.full_name == "Kamalesh S"

    def test_create_user_requires_email(self) -> None:
        with pytest.raises(ValueError, match="email address is required"):
            User.objects.create_user(email="", password="StrongPassword123!")

    def test_create_superuser_validates_flags_and_password(self) -> None:
        with pytest.raises(ValueError, match="is_staff=True"):
            User.objects.create_superuser(
                email="admin@example.com",
                password="StrongPassword123!",
                is_staff=False,
            )

        with pytest.raises(ValueError, match="is_superuser=True"):
            User.objects.create_superuser(
                email="admin@example.com",
                password="StrongPassword123!",
                is_superuser=False,
            )

        with pytest.raises(ValueError, match="must have a password"):
            User.objects.create_superuser(email="admin@example.com", password=None)


@pytest.mark.django_db
class TestCustomUserDatabase:
    """Database-dependent tests for User persistence, auth flows, and RBAC."""

    def test_create_user_persists_normalized_email_and_hashed_password(self) -> None:
        user = User.objects.create_user(
            email="  Employee.One@Example.COM ",
            password="StrongPassword123!",
            first_name="Employee",
            last_name="One",
            role=User.Role.HR_MANAGER,
        )
        fetched = User.objects.get(pk=user.pk)
        assert fetched.email == "employee.one@example.com"
        assert fetched.role == User.Role.HR_MANAGER
        assert fetched.check_password("StrongPassword123!") is True

    def test_duplicate_email_raises_integrity_error(self) -> None:
        User.objects.create_user(email="dup@example.com", password="StrongPassword123!")
        with pytest.raises(IntegrityError):
            User.objects.create(email="dup@example.com", password="StrongPassword123!")

    def test_login_refresh_logout_and_profile_update_cannot_elevate_role(self) -> None:
        client = APIClient()
        employee = User.objects.create_user(
            email="emp@example.com",
            password="EmpPassword123!",
            first_name="Rahul",
            last_name="Kumar",
            role=User.Role.EMPLOYEE,
        )

        # Invalid password rejected
        bad_login = client.post("/api/v1/auth/login/", {"email": "emp@example.com", "password": "wrong"})
        assert bad_login.status_code == status.HTTP_401_UNAUTHORIZED

        # Valid login returns JWT + user
        login_res = client.post("/api/v1/auth/login/", {"email": "emp@example.com", "password": "EmpPassword123!"})
        assert login_res.status_code == status.HTTP_200_OK
        access = login_res.json()["access"]
        refresh = login_res.json()["refresh"]

        # Employee cannot elevate role via /auth/me/
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
        patch_res = client.patch(
            "/api/v1/auth/me/",
            {"full_name": "Rahul K", "phone": "9876543210", "role": "ADMIN", "is_staff": True},
        )
        assert patch_res.status_code == status.HTTP_200_OK
        employee.refresh_from_db()
        assert employee.role == User.Role.EMPLOYEE
        assert employee.is_staff is False
        assert employee.phone == "9876543210"

        # Employee cannot access Admin user creation
        users_res = client.get("/api/v1/users/")
        assert users_res.status_code == status.HTTP_403_FORBIDDEN

        # Refresh token works, then logout revokes refresh token
        refresh_res = client.post("/api/v1/auth/refresh/", {"refresh": refresh})
        assert refresh_res.status_code == status.HTTP_200_OK
        new_refresh = refresh_res.json()["refresh"]

        logout_res = client.post("/api/v1/auth/logout/", {"refresh": new_refresh})
        assert logout_res.status_code == status.HTTP_200_OK

        revoked_res = client.post("/api/v1/auth/refresh/", {"refresh": new_refresh})
        assert revoked_res.status_code == status.HTTP_401_UNAUTHORIZED

    def test_admin_can_create_user_and_user_can_change_password(self) -> None:
        client = APIClient()
        admin = User.objects.create_superuser(
            email="admin@example.com",
            password="AdminPassword123!",
            first_name="Kamalesh",
            last_name="S",
        )
        client.force_authenticate(user=admin)

        create_res = client.post(
            "/api/v1/users/",
            {
                "name": "Priya Sharma",
                "email": "priya@example.com",
                "password": "HrPassword123!",
                "role": "HR Manager",
            },
        )
        assert create_res.status_code == status.HTTP_201_CREATED
        assert create_res.json()["role"] == User.Role.HR_MANAGER

        hr_user = User.objects.get(email="priya@example.com")
        client.force_authenticate(user=hr_user)
        cp_res = client.post(
            "/api/v1/auth/change-password/",
            {
                "current_password": "HrPassword123!",
                "new_password": "NewHrPassword123!",
                "confirm_password": "NewHrPassword123!",
            },
        )
        assert cp_res.status_code == status.HTTP_200_OK
        hr_user.refresh_from_db()
        assert hr_user.check_password("NewHrPassword123!") is True
